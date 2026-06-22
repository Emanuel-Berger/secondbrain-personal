"""
scheduler.py
-------------
Laeuft als Hintergrund-Thread innerhalb des FastAPI-Prozesses.
Prueft jede Minute ob eine konfigurierte Uhrzeit erreicht ist und
loest dann den Wiki-Agenten aus, genau wie der manuelle Button.

Design-Entscheidungen:
- Thread statt separatem Prozess: einfacher, keine zusaetzliche Infrastruktur.
  Faellt der FastAPI-Prozess aus, faellt der Scheduler mit - das ist akzeptabel
  fuer ein persoenliches Second Brain.
- 60s Schlaf-Intervall: reicht fuer minuten-genaue Aufloesung, vernachlaessigbarer
  CPU-Verbrauch.
- Doppel-Ausloesung verhindern: 'was_already_triggered_today()' in der DB stellt
  sicher, dass ein Lauf pro konfigurierter Uhrzeit und Tag genuegt, auch wenn
  der Scheduler die Minute mehrfach 'sieht' (z.B. nach Neustart).
"""

import sys
import threading
import time
from datetime import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent / "backend"))
sys.path.append(str(Path(__file__).parent))
import database  # noqa: E402

_stop_event = threading.Event()
_scheduler_thread: threading.Thread | None = None


def _run_scheduled_agent(time_hhmm: str):
    """Fuehrt den Agenten aus und protokolliert das Ergebnis."""
    import wiki_agent  # lazy import, damit der Scheduler auch ohne Key startet
    print(f"[Scheduler] Automatischer Agent-Lauf ausgeloest um {time_hhmm}")
    result = wiki_agent.run_agent()
    database.log_agent_run(
        trigger="scheduled",
        status=result["status"],
        summary=f"[{time_hhmm}] " + (result.get("summary") or result.get("error") or ""),
    )
    print(f"[Scheduler] Lauf beendet: {result['status']}")


def _scheduler_loop():
    """Hauptschleife: prueft jede Minute ob ein Lauf faellig ist."""
    print("[Scheduler] Gestartet.")
    while not _stop_event.is_set():
        now = datetime.now()
        current_hhmm = now.strftime("%H:%M")

        try:
            scheduled = database.get_schedule_times(only_enabled=True)
            for entry in scheduled:
                if entry["time_hhmm"] == current_hhmm:
                    if not database.was_already_triggered_today(current_hhmm):
                        # In eigenem Thread starten, damit der Scheduler-Loop
                        # nicht blockiert waehrend der Agent laeuft
                        t = threading.Thread(
                            target=_run_scheduled_agent,
                            args=(current_hhmm,),
                            daemon=True,
                        )
                        t.start()
        except Exception as e:
            print(f"[Scheduler] Fehler bei Prüfung: {e}")

        # Bis zur naechsten vollen Minute schlafen (maximal 60s, mindestens 1s)
        seconds_to_sleep = 60 - datetime.now().second
        _stop_event.wait(timeout=max(seconds_to_sleep, 1))

    print("[Scheduler] Gestoppt.")


def start_scheduler():
    """Startet den Scheduler-Thread. Wird beim FastAPI-Startup aufgerufen."""
    global _scheduler_thread
    if _scheduler_thread and _scheduler_thread.is_alive():
        return  # Bereits laufend
    _stop_event.clear()
    _scheduler_thread = threading.Thread(target=_scheduler_loop, daemon=True, name="scheduler")
    _scheduler_thread.start()


def stop_scheduler():
    """Stoppt den Scheduler-Thread. Wird beim FastAPI-Shutdown aufgerufen."""
    _stop_event.set()
    if _scheduler_thread:
        _scheduler_thread.join(timeout=5)
