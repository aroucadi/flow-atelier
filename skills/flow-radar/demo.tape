Output assets/demo.gif

Set FontSize 14
Set Width 1200
Set Height 680
Set Padding 20
Set Theme "Catppuccin Mocha"

Type "python3 scripts/squad_health_radar.py --input fixtures/sample_squad_snapshot.json --format table"
Enter
Sleep 4s

Type "python3 scripts/audit_coaching_report.py fixtures/sample_coaching_report.md --format table"
Enter
Sleep 4s
