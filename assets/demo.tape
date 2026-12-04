# VHS tape recipe for Flow Atelier Terminal Demo
# Output: assets/demo.gif

Output assets/demo.gif
Set FontSize 14
Set Width 1200
Set Height 640
Set Theme "Obsidian"
Set Padding 20

Type "agy plugin validate ."
Enter
Sleep 2s

Type "py skills/flow-radar/scripts/squad_health_radar.py --projects BOP,SO40,HDG --days 30 --format table"
Enter
Sleep 3.5s

Type "py scripts/generate_squad_communication.py --project BOP --audience techlead --channel slack"
Enter
Sleep 3.5s
