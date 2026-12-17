
import unittest

from sap_verifier import verify_action_payload


class TestEntityGrounding(unittest.TestCase):

    def setUp(self):
        self.payload = {
            "action_id": "ACT-TEST01",
            "action_type": "GRID_THERMAL_CONTAINMENT",
            "target_system": "OMNESIGHT_SOVEREIGN_GRID",
            "target_entity_id": "NODE_2",
            "confidence_score": 0.99,
            "financial_impact_usd": 100.0,
            "parameters": {
                "power_kw": 40,
                "max_power_kw": 55,
                "temp_c": 60,
                "t_max_c": 72,
                "aux_bypass": 0,
                "load_shed": 1
            }
        }

    def test_exact_key_value_match_is_accepted(self):
        telemetry = "target=NODE_2 | leak_node=2"
        report = verify_action_payload(self.payload, telemetry)
        self.assertEqual(report.state, "COMMITTED")
        self.assertTrue(report.is_valid)

    def test_exact_json_match_is_accepted(self):
        telemetry = '{"target_entity_id": "NODE_2", "status": "active"}'
        report = verify_action_payload(self.payload, telemetry)
        self.assertEqual(report.state, "COMMITTED")
        self.assertTrue(report.is_valid)

    def test_exact_hyphenated_entity_match_is_accepted(self):
        self.payload["target_entity_id"] = "NODE_2-BACKUP"
        telemetry = "target=NODE_2-BACKUP"
        report = verify_action_payload(self.payload, telemetry)
        self.assertEqual(report.state, "COMMITTED")
        self.assertTrue(report.is_valid)

    def test_prefix_collision_is_rejected(self):
        telemetry = "target=NODE_20"
        report = verify_action_payload(self.payload, telemetry)
        self.assertFalse(report.is_valid)

    def test_hyphenated_suffix_collision_is_rejected(self):
        telemetry = "target=NODE_2-BACKUP"
        report = verify_action_payload(self.payload, telemetry)
        self.assertFalse(report.is_valid)

    def test_hyphenated_prefix_collision_is_rejected(self):
        telemetry = "target=BACKUP-NODE_2"
        report = verify_action_payload(self.payload, telemetry)
        self.assertFalse(report.is_valid)

    def test_missing_entity_is_rejected(self):
        telemetry = "target=NODE_5"
        report = verify_action_payload(self.payload, telemetry)
        self.assertFalse(report.is_valid)


if __name__ == "__main__":
    unittest.main()
