import unittest

from pmc_agent.enterprise_router import EnterpriseAgentRouter, EnterpriseRouteMode


class EnterpriseAgentRouterTests(unittest.TestCase):
    def test_standard_read_only_task_uses_classic_lane(self):
        decision = EnterpriseAgentRouter().decide("检查 A100 是否有缺货风险")

        self.assertEqual(decision.mode, EnterpriseRouteMode.CLASSIC)
        self.assertIn("standard_read_only_business_task", decision.signals)

    def test_complex_goal_uses_agentic_lane(self):
        decision = EnterpriseAgentRouter().decide("为什么 A100 最近老是断货，帮我做全链路诊断")

        self.assertEqual(decision.mode, EnterpriseRouteMode.AGENTIC)
        self.assertIn("complex_or_exploratory_goal", decision.signals)

    def test_approval_intent_uses_workflow_lane(self):
        decision = EnterpriseAgentRouter().decide("确认 A100 采购下单")

        self.assertEqual(decision.mode, EnterpriseRouteMode.WORKFLOW)
        self.assertIn("approval_or_write_intent", decision.signals)

    def test_rule_question_uses_knowledge_lane(self):
        decision = EnterpriseAgentRouter().decide("解释一下安全库存规则和字段口径")

        self.assertEqual(decision.mode, EnterpriseRouteMode.KNOWLEDGE)
        self.assertIn("knowledge_or_policy_query", decision.signals)


if __name__ == "__main__":
    unittest.main()
