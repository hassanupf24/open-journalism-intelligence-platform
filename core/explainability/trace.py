"""
Reasoning Trace - Step-by-step reasoning documentation.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
import json


class StepType(Enum):
    INPUT = "input"
    PROCESSING = "processing"
    DECISION = "decision"
    OUTPUT = "output"


@dataclass
class TraceStep:
    """A single step in a reasoning trace."""
    step_id: int
    step_type: StepType
    description: str
    inputs: dict[str, Any]
    outputs: dict[str, Any]
    duration_ms: float
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> dict:
        return {
            "step_id": self.step_id,
            "type": self.step_type.value,
            "description": self.description,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "duration_ms": self.duration_ms,
        }


class ReasoningTrace:
    """Complete reasoning trace for an operation."""
    
    def __init__(self, operation_name: str):
        self.operation_name = operation_name
        self.steps: list[TraceStep] = []
        self.start_time = datetime.utcnow()
        self._step_counter = 0
    
    def add_step(self, step_type: StepType, description: str,
                 inputs: dict = None, outputs: dict = None,
                 duration_ms: float = 0.0) -> TraceStep:
        self._step_counter += 1
        step = TraceStep(
            step_id=self._step_counter,
            step_type=step_type,
            description=description,
            inputs=inputs or {},
            outputs=outputs or {},
            duration_ms=duration_ms,
        )
        self.steps.append(step)
        return step
    
    def to_markdown(self) -> str:
        lines = [f"# Reasoning Trace: {self.operation_name}",
                 f"Started: {self.start_time.isoformat()}", ""]
        for step in self.steps:
            icon = {"input": "📥", "processing": "⚙️", 
                    "decision": "🔀", "output": "📤"}.get(step.step_type.value, "•")
            lines.append(f"{icon} **Step {step.step_id}**: {step.description}")
            if step.outputs:
                lines.append(f"   Result: {json.dumps(step.outputs, default=str)[:100]}")
        return "\n".join(lines)
    
    def get_total_duration(self) -> float:
        return sum(s.duration_ms for s in self.steps)
