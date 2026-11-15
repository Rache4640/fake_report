from src.mock_generators import ReportMockFactory


def test_generators():
    # בדיקת דוח סוג A
    factory_a = ReportMockFactory.get_generator('A')
    report_a = factory_a.generate({})

    print(f"דוח סוג A נוצר עבור: {report_a['employee_name']}")
    print(f"סך ימים: {report_a['summary_data']['total_days']}")
    print(f"סך שעות חודשיות: {report_a['summary_data']['total_hours']}")

    # וידוא ששעת היציאה אכן אחרי שעת הכניסה בשורות
    for row in report_a['rows']:
        assert row['exit_time'] > row[
            'entry_time'], f"שגיאה: שעת היציאה ({row['exit_time']}) אינה מאוחרת משעת הכניסה ({row['entry_time']})"

    print("כל הבדיקות לדוח סוג A עברו בהצלחה!\n")

    # בדיקת דוח סוג B
    factory_b = ReportMockFactory.get_generator('B')
    report_b = factory_b.generate({})

    print(f"דוח סוג B נוצר עבור: {report_b['employee_name']}")
    print(f"סך ימים: {report_b['summary_data']['total_days']}")
    print(f"סך שעות חודשיות: {report_b['summary_data']['total_hours']}")

    for row in report_b['rows']:
        assert row['exit_time'] > row[
            'entry_time'], f"שגיאה: שעת היציאה ({row['exit_time']}) אינה מאוחרת משעת הכניסה ({row['entry_time']})"

    print("כל הבדיקות לדוח סוג B עברו בהצלחה!")


if __name__ == "__main__":
    test_generators()