import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ComplianceCalendarPageTests(unittest.TestCase):
    def test_calendar_is_a_separate_workspace_page(self):
        workspace = (ROOT / "static" / "workspace.html").read_text()
        main = (ROOT / "app" / "main.py").read_text()
        self.assertIn('href="/compliance-calendar"', workspace)
        self.assertIn('@app.get("/compliance-calendar"', main)
        self.assertIn('compliance-calendar.html', main)

    def test_calendar_is_local_first_and_has_core_controls(self):
        page = (ROOT / "static" / "compliance-calendar.html").read_text()
        for marker in (
            'id="eventTitle"', 'id="eventDate"', 'id="eventCategory"',
            'id="eventReminder"', 'id="eventRepeat"', 'id="eventList"',
            'id="exportBtn"', 'localStorage', 'bharatlegal_compliance_calendar_v1',
            'does not send background, email or push notifications',
        ):
            self.assertIn(marker, page)
        self.assertNotIn('fetch("/api/', page)
        self.assertIn('Confirmed due date', page)
        self.assertIn('does not calculate or prescribe statutory due dates', page)

    def test_repeat_occurrence_is_created_only_after_user_marks_complete(self):
        page = (ROOT / "static" / "compliance-calendar.html").read_text()
        self.assertIn('function nextDueDate', page)
        self.assertIn('generatedFrom:x.id', page)
        self.assertIn('if(x.repeat&&x.repeat!=="none"', page)


if __name__ == "__main__":
    unittest.main()
