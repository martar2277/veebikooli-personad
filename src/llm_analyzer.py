"""LLM-based profile analysis with support for OpenAI and Google Gemini."""

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

import pandas as pd
from tqdm import tqdm

from .utils.logger import get_logger
from .utils.config import get_api_key
from .utils.validators import validate_json_response

logger = get_logger(__name__)


class LLMAnalyzer:
    """Analyzes profiles using LLM (OpenAI GPT or Google Gemini)."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize LLM analyzer with configuration.

        Args:
            config: Configuration dictionary with llm_analysis section
        """
        self.config = config['llm_analysis']
        self.provider = self.config['provider']
        self.model = self.config['model']
        self.temperatures = self.config.get('temperatures', [0.7])
        self.max_retries = self.config.get('max_retries', 2)
        self.retry_sleep = self.config.get('retry_sleep', 1.0)
        self.checkpoint_every = self.config.get('checkpoint_every', 50)
        self.expected_keys = set(self.config['prompt']['expected_keys'])

        # Performance settings
        perf_config = config.get('performance', {})
        self.parallel = perf_config.get('parallel_llm_calls', False)
        self.max_workers = perf_config.get('max_workers', 5)

        # Initialize LLM client
        self.client = self._initialize_client()

        logger.info(
            f"Initialized LLMAnalyzer: provider={self.provider}, "
            f"model={self.model}, parallel={self.parallel}"
        )

    def _initialize_client(self):
        """Initialize appropriate LLM client based on provider."""
        api_key = get_api_key(self.provider)

        if self.provider == 'openai':
            from openai import OpenAI
            return OpenAI(api_key=api_key)
        elif self.provider == 'google':
            from google import genai
            return genai.Client(api_key=api_key)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")

    def analyze_profiles(
        self,
        df: pd.DataFrame,
        checkpoint_path: Optional[str] = None,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Analyze profiles using LLM.

        Args:
            df: DataFrame with profiles to analyze
            checkpoint_path: Path for checkpointing progress
            limit: Limit number of profiles to process (for testing)

        Returns:
            DataFrame with LLM responses
        """
        logger.info(f"Starting LLM analysis of {len(df)} profiles...")

        # Ensure profile_id exists
        if 'profile_id' not in df.columns:
            df = df.reset_index(drop=True)
            df['profile_id'] = df.index

        # Create profile text column if needed
        if 'profiil' not in df.columns:
            df = self._create_profile_text(df)

        # Limit if specified
        if limit:
            df = df.head(limit)
            logger.info(f"Limited to first {limit} profiles for processing")

        # Clear checkpoint file if starting fresh
        if checkpoint_path and Path(checkpoint_path).exists():
            logger.info(f"Resuming from existing checkpoint: {checkpoint_path}")
        elif checkpoint_path:
            Path(checkpoint_path).parent.mkdir(parents=True, exist_ok=True)

        # Process profiles
        if self.parallel and len(df) > 1:
            responses = self._analyze_parallel(df, checkpoint_path)
        else:
            responses = self._analyze_sequential(df, checkpoint_path)

        result_df = pd.DataFrame(responses)
        logger.info(f"LLM analysis complete: {len(result_df)} responses collected")

        return result_df

    def _create_profile_text(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create profile text column from all other columns."""
        logger.info("Creating profile text from columns...")

        cols_to_join = [col for col in df.columns if col != 'profile_id']
        df['profiil'] = df[cols_to_join].astype(str).apply(' '.join, axis=1)

        return df

    def _analyze_sequential(
        self,
        df: pd.DataFrame,
        checkpoint_path: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Analyze profiles sequentially."""
        all_responses = []
        processed_count = 0

        for _, row in tqdm(df.iterrows(), total=len(df), desc="Analyzing profiles"):
            profile_id = int(row['profile_id'])
            profile_text = str(row['profiil'])

            # Analyze with multiple temperatures
            profile_responses = self._analyze_single_profile(profile_id, profile_text)
            all_responses.extend(profile_responses)
            processed_count += 1

            # Checkpoint periodically
            if checkpoint_path and processed_count % self.checkpoint_every == 0:
                self._append_to_checkpoint(checkpoint_path, profile_responses)

        # Final checkpoint
        if checkpoint_path and all_responses:
            self._append_to_checkpoint(checkpoint_path, all_responses)

        return all_responses

    def _analyze_parallel(
        self,
        df: pd.DataFrame,
        checkpoint_path: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Analyze profiles in parallel using ThreadPoolExecutor."""
        all_responses = []
        processed_count = 0

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_profile = {
                executor.submit(
                    self._analyze_single_profile,
                    int(row['profile_id']),
                    str(row['profiil'])
                ): int(row['profile_id'])
                for _, row in df.iterrows()
            }

            # Process completed tasks with progress bar
            with tqdm(total=len(df), desc="Analyzing profiles (parallel)") as pbar:
                for future in as_completed(future_to_profile):
                    try:
                        profile_responses = future.result()
                        all_responses.extend(profile_responses)
                        processed_count += 1

                        # Checkpoint periodically
                        if checkpoint_path and processed_count % self.checkpoint_every == 0:
                            self._append_to_checkpoint(checkpoint_path, profile_responses)

                    except Exception as e:
                        profile_id = future_to_profile[future]
                        logger.error(f"Error processing profile {profile_id}: {e}")

                    pbar.update(1)

        # Final checkpoint
        if checkpoint_path and all_responses:
            self._append_to_checkpoint(checkpoint_path, all_responses)

        return all_responses

    def _analyze_single_profile(
        self,
        profile_id: int,
        profile_text: str
    ) -> List[Dict[str, Any]]:
        """
        Analyze a single profile with multiple temperature settings.

        Args:
            profile_id: Profile identifier
            profile_text: Profile description text

        Returns:
            List of response dictionaries (one per temperature)
        """
        prompt = self._build_prompt(profile_text)
        responses = []

        for repeat_id, temperature in enumerate(self.temperatures):
            response = self._call_llm(prompt, temperature)
            response['profile_id'] = profile_id
            response['repeat_id'] = repeat_id
            response['prompt_text'] = prompt
            responses.append(response)

        return responses

    def _build_prompt(self, profile_text: str) -> str:
        """
        Build prompt for LLM analysis.

        Args:
            profile_text: Profile description

        Returns:
            Complete prompt string
        """
        system_role = self.config['prompt'].get(
            'system_role',
            "Sa oled ise ettevõtja ja samas ka kogenud ettevõtlusnõustaja ja täiskasvanuõppe nõustaja."
        )

        tail = """
SOBIVAIM KOMBINATSIOON:
Milline on talle hetkel tõenäoliselt kõige sobivam ettevõtluse, vaba aja ning palgatöö kombinatsioon? Vali järgmiste hulgast:
1. Täisajaline ettevõtlus oma ettevõtte omanikuna ja palgates töötajaid.
2. Täisajaline ettevõtlus oma ettevõtte omanikuna ilma palgatöötajateta.
3. Osaajaline ettevõtlus oma ettevõtte omanikuna ja palgates töötajaid.
4. Osaajaline ettevõtlus oma ettevõtte omanikuna ilma palgatöötajateta.
5. Osaajaline ettevõtlus oma ettevõtte omanikuna, palgates töötajaid ja osaline koormus palgatöötajana.
6. Osaajaline ettevõtlus oma ettevõtte omanikuna ilma töötajateta ja osaline koormus palgatöötajana.
7. Lepingulised tööd ja osaline koormus palgatöötajana.
8. Mitu osaajalist töölepingut.
9. Ainult lepingulised tööd.

VÄLJAKUTSED:
Millised võiksid olla tema peamised väljakutsed? Vali üks kuni kolm järgmiste hulgast:
1. Vähe aega.
2. Vähe oskusi.
3. Vähe motivatsiooni.
4. Vähe kognitiivseid võimeid.
5. Vähe valdkondlikke/erialaseid teadmisi.
6. Vähe enesekontrolli.

VAJADUSED:
Kirjelda tema vajadusi järgmiste muutujate lõikes. Iga muutuja korral anna üks kuni kolm soovitust:
{"vajalike teadmiste valdkond": " ",
 "vajalike teadmiste tase": " ",
 "vajalike teadmiste maht": " ",
 "õppimismeetod": " "}

Vastused kirjuta selles formaadis (kehtiv JSON, ära lisa selgitusi):
{"Sobivaim kombinatsioon": " ",
 "Väljakutsed": " ",
 "Vajadused": {"vajalike teadmiste valdkond": " ",
               "vajalike teadmiste tase": " ",
               "vajalike teadmiste maht": " ",
               "õppimismeetod": " "}}
""".strip()

        return f"{system_role} Loe järgmise isiku kirjeldust ja anna oma soovitused:\n\nPROFIIL: {profile_text}\n\n{tail}"

    def _call_llm(
        self,
        prompt: str,
        temperature: float
    ) -> Dict[str, Any]:
        """
        Call LLM API with retry logic.

        Args:
            prompt: Prompt text
            temperature: Temperature setting

        Returns:
            Response dictionary with parsed results
        """
        for attempt in range(self.max_retries + 1):
            try:
                if self.provider == 'openai':
                    raw_text = self._call_openai(prompt, temperature)
                elif self.provider == 'google':
                    raw_text = self._call_google(prompt, temperature)
                else:
                    raise ValueError(f"Unknown provider: {self.provider}")

                # Validate and parse response
                is_valid, parsed, error = validate_json_response(raw_text, self.expected_keys)

                # Try repair if invalid
                if not is_valid and attempt < self.max_retries:
                    logger.debug(f"Parse failed ({error}), attempting repair...")
                    raw_text = self._repair_json(raw_text)
                    is_valid, parsed, error = validate_json_response(raw_text, self.expected_keys)

                    if is_valid:
                        logger.debug("Repair succeeded")
                        return {
                            'raw_text': raw_text,
                            'json_ok': True,
                            'parsed_json': parsed,
                            'parse_error': '',
                            'model': self.model,
                            'temperature': temperature,
                            'repaired': True,
                            'ts': datetime.now(timezone.utc).isoformat()
                        }

                return {
                    'raw_text': raw_text,
                    'json_ok': is_valid,
                    'parsed_json': parsed if is_valid else None,
                    'parse_error': '' if is_valid else error,
                    'model': self.model,
                    'temperature': temperature,
                    'repaired': False,
                    'ts': datetime.now(timezone.utc).isoformat()
                }

            except Exception as e:
                logger.warning(f"API call failed (attempt {attempt + 1}/{self.max_retries + 1}): {e}")
                if attempt < self.max_retries:
                    time.sleep(self.retry_sleep)
                    continue

                return {
                    'raw_text': None,
                    'json_ok': False,
                    'parsed_json': None,
                    'parse_error': f"api_error: {e}",
                    'model': self.model,
                    'temperature': temperature,
                    'repaired': False,
                    'ts': datetime.now(timezone.utc).isoformat()
                }

        return {}

    def _call_openai(self, prompt: str, temperature: float) -> str:
        """Call OpenAI API."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            response_format={"type": "json_object"}
        )
        return response.choices[0].message.content

    def _call_google(self, prompt: str, temperature: float) -> str:
        """Call Google Gemini API."""
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={
                'temperature': temperature,
                'response_mime_type': 'application/json'
            }
        )
        return response.text

    def _repair_json(self, raw_text: str) -> str:
        """Attempt to repair malformed JSON response."""
        repair_prompt = (
            "Paranda alljärgnev vastus nii, et see oleks kehtiv JSON täpselt antud skeemi järgi. "
            "Ära lisa ühtegi uut välja.\n\n"
            f"ORIGINAAL VASTUS:\n{raw_text}"
        )

        if self.provider == 'openai':
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": repair_prompt}],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            return response.choices[0].message.content
        elif self.provider == 'google':
            response = self.client.models.generate_content(
                model=self.model,
                contents=repair_prompt,
                config={'temperature': 0.2, 'response_mime_type': 'application/json'}
            )
            return response.text

        return raw_text

    def _append_to_checkpoint(self, path: str, records: List[Dict]) -> None:
        """Append records to checkpoint file in JSONL format."""
        with open(path, 'a', encoding='utf-8') as f:
            for record in records:
                f.write(json.dumps(record, ensure_ascii=False) + '\n')
