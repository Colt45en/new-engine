"""Policy system for World Engine backend"""

import time
from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass

class RiskTier(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class PolicyDecision(Enum):
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"

@dataclass
class PolicyRule:
    action: str
    risk_tier: RiskTier
    conditions: Dict[str, Any]
    decision: PolicyDecision
    auth_tokens: List[str]  # Required tokens for this action

@dataclass
class PolicyCheckResult:
    decision: PolicyDecision
    reason: str
    required_tokens: List[str]
    risk_tier: RiskTier

class PolicyRegistry:
    """Registry for action-specific policies with risk tiers and auth checks"""
    
    def __init__(self) -> None:
        self.policies: Dict[str, PolicyRule] = {}
        self._init_default_policies()
    
    def _init_default_policies(self) -> None:
        """Initialize default policies for common actions"""
        self.register_policy(PolicyRule(
            action="spawn_world",
            risk_tier=RiskTier.MEDIUM,
            conditions={"max_worlds_per_user": 10},
            decision=PolicyDecision.ALLOW,
            auth_tokens=["world_creator"]
        ))
        
        self.register_policy(PolicyRule(
            action="step_simulation",
            risk_tier=RiskTier.LOW,
            conditions={"max_steps_per_request": 100},
            decision=PolicyDecision.ALLOW,
            auth_tokens=[]
        ))
        
        self.register_policy(PolicyRule(
            action="delete_world",
            risk_tier=RiskTier.HIGH,
            conditions={"require_confirmation": True},
            decision=PolicyDecision.REQUIRE_APPROVAL,
            auth_tokens=["admin", "world_deleter"]
        ))
        
        self.register_policy(PolicyRule(
            action="start_replay",
            risk_tier=RiskTier.LOW,
            conditions={},
            decision=PolicyDecision.ALLOW,
            auth_tokens=[]
        ))
    
    def register_policy(self, rule: PolicyRule) -> None:
        """Register a new policy rule"""
        self.policies[rule.action] = rule
    
    def check_policy(self, action: str, context: Dict[str, Any], 
                    user_tokens: Optional[List[str]] = None) -> PolicyCheckResult:
        """
        Check if an action is allowed based on policies
        
        Args:
            action: The action being performed
            context: Context data (user_id, params, etc.)
            user_tokens: Authentication tokens the user has
            
        Returns:
            PolicyCheckResult with decision and details
        """
        user_tokens = user_tokens or []
        
        # Get policy for action
        policy: PolicyRule | None = self.policies.get(action)
        if not policy:
            # Default deny for unknown actions
            return PolicyCheckResult(
                decision=PolicyDecision.DENY,
                reason=f"No policy defined for action: {action}",
                required_tokens=[],
                risk_tier=RiskTier.CRITICAL
            )
        
        # Check conditions
        if not self._check_conditions(policy.conditions, context):
            return PolicyCheckResult(
                decision=PolicyDecision.DENY,
                reason="Policy conditions not met",
                required_tokens=policy.auth_tokens,
                risk_tier=policy.risk_tier
            )
        
        # Check authentication tokens
        missing_tokens: List[str] = [token for token in policy.auth_tokens if token not in user_tokens]
        if missing_tokens:
            return PolicyCheckResult(
                decision=PolicyDecision.DENY,
                reason=f"Missing required tokens: {missing_tokens}",
                required_tokens=policy.auth_tokens,
                risk_tier=policy.risk_tier
            )
        
        # All checks passed
        return PolicyCheckResult(
            decision=policy.decision,
            reason="Policy check passed",
            required_tokens=policy.auth_tokens,
            risk_tier=policy.risk_tier
        )
    
    def _check_conditions(self, conditions: Dict[str, Any], context: Dict[str, Any]) -> bool:
        """Check if context meets policy conditions"""
        for key, expected in conditions.items():
            actual: Any | None = context.get(key)
            if actual is None:
                return False
            
            # Simple equality check (can be extended for more complex logic)
            if actual != expected:
                return False
        
        return True
    
    def get_policy_bundle(self, risk_tier: Optional[RiskTier] = None) -> Dict[str, Any]:
        """Get all policies, optionally filtered by risk tier"""
        if risk_tier:
            policies: List[PolicyRule] = [p for p in self.policies.values() if p.risk_tier == risk_tier]
        else:
            policies: List[PolicyRule] = list(self.policies.values())
        
        return {
            "policies": [
                {
                    "action": p.action,
                    "risk_tier": p.risk_tier.value,
                    "decision": p.decision.value,
                    "required_tokens": p.auth_tokens
                } for p in policies
            ],
            "total_count": len(policies),
            "generated_at": time.time()
        }

# Global policy registry instance
policy_registry = PolicyRegistry()