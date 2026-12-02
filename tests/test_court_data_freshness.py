import unittest
from datetime import datetime, timedelta, timezone

from app.court_data.freshness import FreshnessPolicy, evaluate_freshness


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 2, 12, 0, tzinfo=timezone.utc)
        self.policy = FreshnessPolicy("bombay-hc", max_age_hours=24)

    def test_recent_verification_is_fresh(self):
        result = evaluate_freshness(self.now - timedelta(hours=12), self.policy, now=self.now)
        self.assertEqual(result.status, "fresh")
        self.assertEqual(result.age_hours, 12.0)

    def test_record_at_threshold_is_fresh(self):
        result = evaluate_freshness(self.now - timedelta(hours=24), self.policy, now=self.now)
        self.assertEqual(result.status, "fresh")

    def test_record_beyond_threshold_is_stale(self):
        result = evaluate_freshness(self.now - timedelta(hours=24, seconds=1), self.policy, now=self.now)
        self.assertEqual(result.status, "stale")

    def test_missing_timestamp_is_never_verified(self):
        result = evaluate_freshness(None, self.policy, now=self.now)
        self.assertEqual(result.status, "never_verified")
        self.assertIsNone(result.age_hours)

    def test_malformed_or_naive_timestamp_is_unknown(self):
        for value in ("not-a-date", "2026-12-02T10:00:00"):
            with self.subTest(value=value):
                self.assertEqual(evaluate_freshness(value, self.policy, now=self.now).status, "unknown")

    def test_iso_utc_timestamp_is_supported(self):
        result = evaluate_freshness("2026-12-02T00:00:00Z", self.policy, now=self.now)
        self.assertEqual(result.status, "fresh")
        self.assertEqual(result.age_hours, 12.0)

    def test_disabled_policy_is_unavailable(self):
        policy = FreshnessPolicy("bombay-hc", 24, enabled=False)
        self.assertEqual(evaluate_freshness(self.now, policy, now=self.now).status, "unavailable")

    def test_naive_now_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_freshness(self.now, self.policy, now=datetime(2026, 12, 2, 12))

    def test_policy_requires_positive_age(self):
        with self.assertRaises(ValueError):
            FreshnessPolicy("bombay-hc", 0)


if __name__ == "__main__":
    unittest.main()
