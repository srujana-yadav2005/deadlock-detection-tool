# Automated Deadlock Detection Tool

A Python GUI application to detect deadlocks using the Wait-For Graph method.

## Features
- Deadlock detection using cycle detection
- Tkinter-based GUI
- Matplotlib graph visualization
- Supports multiple processes and resources

## How to Run
1. Install matplotlib:
   pip install matplotlib
2. Run:
   python deadlock_tool.py

## Sample Input
P1: Holds R1, Waits R3  
P2: Holds R2, Waits R1  
P3: Holds R3, Waits R2

## Output
Detects deadlock and displays the Wait-For Graph.

## Author
C.Srujana

##Screenshot
![Deadlock Tool UI](screenshots/ui.png)

