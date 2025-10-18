"""
Perception Layer: Translates raw user input into structured information.
Responsible for understanding and extracting facts from user queries.
"""

import logging
import google.generativeai as genai
from typing import Dict, Any
from models import PerceptionOutput, UserPreferences
import json

logger = logging.getLogger(__name__)


class PerceptionLayer:
    """
    Handles input perception and entity extraction.
    Converts unstructured user input into structured PerceptionOutput.
    """

    def __init__(self, model: genai.GenerativeModel, user_prefs: UserPreferences):
        self.model = model
        self.user_prefs = user_prefs
        logger.info("Perception Layer initialized")

    def extract_facts(self, user_input: str) -> PerceptionOutput:
        """
        Extract key facts and entities from user input.

        Args:
            user_input: Raw user question/command

        Returns:
            PerceptionOutput with structured extracted information
        """
        logger.debug(f"Extracting facts from: {user_input}")

        prompt = f"""
        Extract key information from this user input and return as JSON.

        User Preferences Context:
        - Location: {self.user_prefs.location}
        - Preferred Channels: {", ".join(self.user_prefs.preferred_channels) if self.user_prefs.preferred_channels else "None"}
        - Preferred Regions: {", ".join(self.user_prefs.preferred_regions) if self.user_prefs.preferred_regions else "None"}

        User Input: "{user_input}"

        Extract and return JSON with these fields:
        - task: Type of task (e.g., "query", "remind", "analyze", "compare")
        - person: Any person mentioned
        - event: Any event mentioned
        - time: Any time reference
        - channel: Sales channel (Retail Store, Online Delivery, Kiosk/Cart)
        - location: Geographic location
        - region: Region (North, South, East, West)
        - metric: What metric they're asking about (sales, units, trends, etc.)
        - extracted_entities: Any other relevant entities as key-value pairs

        Return ONLY valid JSON, no markdown formatting.
        """

        try:
            response = self.model.generate_content(prompt)
            cleaned_response = (
                response.text.strip().replace("```json", "").replace("```", "")
            )
            extracted = json.loads(cleaned_response)

            # Apply user preferences as defaults if not specified
            if not extracted.get("location") and self.user_prefs.location:
                extracted["location"] = self.user_prefs.location

            if not extracted.get("region") and self.user_prefs.preferred_regions:
                extracted["region"] = self.user_prefs.preferred_regions[0]

            output = PerceptionOutput(**extracted)
            logger.info(
                f"Extracted perception: task={output.task}, entities={len(output.extracted_entities)}"
            )
            return output

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            # Fallback to basic extraction
            return PerceptionOutput(
                task="query", extracted_entities={"raw_input": user_input}
            )
        except Exception as e:
            logger.error(f"Error in perception layer: {e}")
            return PerceptionOutput(
                task="error",
                extracted_entities={"error": str(e), "raw_input": user_input},
            )

    def analyze_query_complexity(self, user_input: str) -> str:
        """
        Determine the complexity level of the query.

        Returns:
            "simple", "medium", or "complex"
        """
        word_count = len(user_input.split())

        complexity_keywords = {
            "complex": [
                "compare",
                "analyze",
                "trend",
                "correlation",
                "breakdown",
                "detailed",
            ],
            "medium": ["group", "filter", "sort", "rank", "top", "bottom"],
            "simple": ["show", "get", "what", "how many", "total"],
        }

        lower_input = user_input.lower()

        if (
            any(kw in lower_input for kw in complexity_keywords["complex"])
            or word_count > 15
        ):
            return "complex"
        elif (
            any(kw in lower_input for kw in complexity_keywords["medium"])
            or word_count > 8
        ):
            return "medium"
        else:
            return "simple"
