from pathlib import Path
from typing import Dict, Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = Field(default="ForMinds AI Matching Service")
    description: str = Field(
        default="Microservice de matching intelligent entre étudiants et opportunités"
    )
    version: str = Field(default="1.0.0")
    host: str = Field(default="127.0.0.1")
    port: int = Field(default=8000)
    transformers_cache: Path = Field(default_factory=lambda: Path("models_cache"))
    model_name: str = Field(default="paraphrase-multilingual-MiniLM-L12-v2")

    # Database settings
    mongodb_uri: str = Field(default="mongodb://localhost:27017")
    mongodb_db_name: str = Field(default="forminds_db")
    mongodb_collection: str = Field(default="jobs")

    # Legacy weights (for backward compatibility)
    semantic_weight: float = Field(default=0.7)
    skill_weight: float = Field(default=0.25)
    location_weight: float = Field(default=0.05)
    location_bonus: float = Field(default=10.0)

    # Enhanced AI weights (Stage 5 defaults for backward compatibility)
    profile_semantic_weight: float = Field(default=0.4)
    skill_complementarity_weight: float = Field(default=0.25)
    interest_overlap_weight: float = Field(default=0.15)
    behavioral_compatibility_weight: float = Field(default=0.1)
    graph_proximity_weight: float = Field(default=0.1)

    # Stage-specific weight dictionaries (Cahier des Charges)
    # Formula: S = alpha*semantic + beta*skills + gamma*interests + delta*behavioral + epsilon*graph
    stage_1_weights: Dict[str, float] = Field(
        default={
            "semantic": 0.15,
            "skills": 0.20,
            "interests": 0.15,
            "behavioral": 0.15,
            "graph": 0.35
        },
        description="Stage 1 (Self-Discovery): Emphasize network discovery"
    )
    stage_2_weights: Dict[str, float] = Field(
        default={
            "semantic": 0.20,
            "skills": 0.22,
            "interests": 0.25,
            "behavioral": 0.15,
            "graph": 0.18
        },
        description="Stage 2 (Ecosystem Discovery): Balanced approach with interest focus"
    )
    stage_3_weights: Dict[str, float] = Field(
        default={
            "semantic": 0.30,
            "skills": 0.25,
            "interests": 0.22,
            "behavioral": 0.13,
            "graph": 0.10
        },
        description="Stage 3 (Contribution Activation): Increase semantic and skill focus"
    )
    stage_4_weights: Dict[str, float] = Field(
        default={
            "semantic": 0.30,
            "skills": 0.28,
            "interests": 0.20,
            "behavioral": 0.12,
            "graph": 0.10
        },
        description="Stage 4 (Growth + Reflection): High skill and semantic emphasis"
    )
    stage_5_weights: Dict[str, float] = Field(
        default={
            "semantic": 0.40,
            "skills": 0.25,
            "interests": 0.10,
            "behavioral": 0.15,
            "graph": 0.10
        },
        description="Stage 5 (Ecosystem Autonomy): Peak semantic similarity and skill focus"
    )

    # Graph analytics settings
    min_interaction_weight: float = Field(default=0.1)
    max_path_length: int = Field(default=3)
    centrality_threshold: float = Field(default=0.7)

    # Embedding settings
    embedding_dimension: int = Field(default=384)
    temporal_decay_factor: float = Field(default=0.95)
    profile_update_threshold: float = Field(default=0.1)

    # Ecosystem health settings
    health_check_interval: int = Field(default=3600)  # seconds
    balance_threshold: float = Field(default=0.8)
    vitality_threshold: float = Field(default=0.6)

    # Mission matching settings
    mission_skill_match_threshold: float = Field(default=0.7)
    max_mission_recommendations: int = Field(default=10)
    participant_selection_limit: int = Field(default=5)

    def get_stage_weights(self, stage: Optional[int] = None) -> Dict[str, float]:
        """
        Get weight dictionary for a specific stage.
        Falls back to Stage 5 (autonomy) if stage is None or invalid.
        
        Args:
            stage: User's current stage (1-5)
        
        Returns:
            Dictionary with keys: semantic, skills, interests, behavioral, graph
        """
        stage_map = {
            1: self.stage_1_weights,
            2: self.stage_2_weights,
            3: self.stage_3_weights,
            4: self.stage_4_weights,
            5: self.stage_5_weights,
        }
        return stage_map.get(stage, self.stage_5_weights)


settings = Settings()
