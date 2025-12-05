#!/opt/homebrew/bin/uv run
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "nba-api",
# ]
# ///
"""
NBA Live Stats Bar - SwiftBar Plugin
Displays live NBA scores in macOS menu bar.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

# Cache configuration
CACHE_DIR = Path.home() / ".cache" / "nba-stats-bar"
CACHE_FILE = CACHE_DIR / "cache.json"
CACHE_EXPIRY_MINUTES = 5
REQUEST_TIMEOUT = 5
MAX_RETRIES = 2


def get_scoreboard_data() -> dict[str, Any] | None:
    """Fetch today's scoreboard data from NBA API."""
    from nba_api.live.nba.endpoints import scoreboard
    
    for attempt in range(MAX_RETRIES):
        try:
            sb = scoreboard.ScoreBoard()
            return sb.get_dict()
        except Exception as e:
            if attempt == MAX_RETRIES - 1:
                print(f"API Error: {e}", file=sys.stderr)
                return None
    return None


def get_playbyplay_data(game_id: str) -> list[dict] | None:
    """Fetch play-by-play data for a specific game."""
    from nba_api.live.nba.endpoints import playbyplay
    
    try:
        pbp = playbyplay.PlayByPlay(game_id=game_id)
        data = pbp.get_dict()
        actions = data.get("game", {}).get("actions", [])
        return actions
    except Exception:
        return None


def load_cache() -> dict[str, Any] | None:
    """Load cached data if valid."""
    try:
        if not CACHE_FILE.exists():
            return None
        
        with open(CACHE_FILE, "r") as f:
            cache = json.load(f)
        
        cached_time = datetime.fromisoformat(cache.get("timestamp", ""))
        if datetime.now() - cached_time < timedelta(minutes=CACHE_EXPIRY_MINUTES):
            return cache.get("data")
    except Exception:
        pass
    return None


def save_cache(data: dict[str, Any]) -> None:
    """Save data to cache."""
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache = {
            "timestamp": datetime.now().isoformat(),
            "data": data,
        }
        with open(CACHE_FILE, "w") as f:
            json.dump(cache, f)
    except Exception:
        pass


def get_game_status(game: dict) -> str:
    """Get game status: 'live', 'final', or 'scheduled'."""
    status = game.get("gameStatus", 1)
    if status == 2:
        return "live"
    elif status == 3:
        return "final"
    return "scheduled"


def get_remaining_seconds(game: dict) -> int:
    """Calculate remaining seconds in game for priority sorting."""
    period = game.get("period", 1)
    clock = game.get("gameClock", "PT12M00.00S")
    
    # Parse clock (format: PT12M00.00S)
    try:
        clock = clock.replace("PT", "").replace("S", "")
        if "M" in clock:
            parts = clock.split("M")
            minutes = int(parts[0])
            seconds = float(parts[1]) if parts[1] else 0
        else:
            minutes = 0
            seconds = float(clock)
        
        current_period_seconds = minutes * 60 + seconds
        
        # Assume 4 quarters of 12 minutes each (720 seconds)
        # OT periods are 5 minutes (300 seconds)
        if period <= 4:
            remaining_periods = 4 - period
            remaining = remaining_periods * 720 + current_period_seconds
        else:
            # Overtime - just use current period seconds
            remaining = current_period_seconds
        
        return int(remaining)
    except Exception:
        return 9999


def select_priority_game(games: list[dict]) -> dict | None:
    """Select the priority game to display in menu bar."""
    live_games = [g for g in games if get_game_status(g) == "live"]
    
    if not live_games:
        return None
    
    # Sort by remaining time (least remaining = highest priority)
    live_games.sort(key=get_remaining_seconds)
    return live_games[0]


def format_team_name(team: dict) -> str:
    """Format team name (abbreviation)."""
    return team.get("teamTricode", "???")


def format_score(game: dict) -> str:
    """Format game score."""
    home = game.get("homeTeam", {})
    away = game.get("awayTeam", {})
    home_score = home.get("score", 0)
    away_score = away.get("score", 0)
    home_name = format_team_name(home)
    away_name = format_team_name(away)
    return f"{away_name} {away_score}-{home_score} {home_name}"


def format_period(game: dict) -> str:
    """Format current period/time."""
    period = game.get("period", 1)
    clock = game.get("gameClock", "")
    
    # Parse clock
    try:
        clock = clock.replace("PT", "").replace("S", "")
        if "M" in clock:
            parts = clock.split("M")
            minutes = int(parts[0])
            seconds = int(float(parts[1])) if parts[1] else 0
            clock_str = f"{minutes}:{seconds:02d}"
        else:
            clock_str = ""
    except Exception:
        clock_str = ""
    
    if period <= 4:
        period_str = f"Q{period}"
    else:
        period_str = f"OT{period - 4}"
    
    if clock_str:
        return f"{period_str} {clock_str}"
    return period_str


def format_play_time(clock: str) -> str:
    """Format play-by-play clock time."""
    try:
        clock = clock.replace("PT", "").replace("S", "")
        if "M" in clock:
            parts = clock.split("M")
            minutes = int(parts[0])
            seconds = int(float(parts[1])) if parts[1] else 0
            return f"{minutes}:{seconds:02d}"
        else:
            return "0:00"
    except Exception:
        return ""


def format_recent_plays(actions: list[dict], max_plays: int = 5) -> list[str]:
    """Format recent play-by-play actions for dropdown display."""
    # Filter actions with descriptions
    plays_with_desc = [a for a in actions if a.get("description")]
    
    # Get most recent plays
    recent = plays_with_desc[-max_plays:] if plays_with_desc else []
    recent.reverse()  # Most recent first
    
    lines = []
    for action in recent:
        desc = action.get("description", "")
        clock = action.get("clock", "")
        time_str = format_play_time(clock)
        # Truncate long descriptions
        if len(desc) > 50:
            desc = desc[:47] + "..."
        lines.append(f"{time_str} {desc}")
    return lines


def format_game_time(game: dict) -> str:
    """Format scheduled game time."""
    game_time = game.get("gameTimeUTC", "")
    if not game_time:
        return ""
    
    try:
        # Parse UTC time
        dt = datetime.fromisoformat(game_time.replace("Z", "+00:00"))
        # Convert to local time
        local_dt = dt.astimezone()
        return local_dt.strftime("%H:%M")
    except Exception:
        return ""


def format_menu_bar(games: list[dict]) -> str:
    """Format menu bar display."""
    if not games:
        return "🏀 No Games"
    
    priority_game = select_priority_game(games)
    
    if priority_game:
        score = format_score(priority_game)
        period = format_period(priority_game)
        return f"🏀 {score} ({period})"
    
    # No live games - show count
    return f"🏀 NBA Games: {len(games)}"


def format_dropdown_game(game: dict) -> str:
    """Format a single game line for dropdown."""
    status = get_game_status(game)
    home = game.get("homeTeam", {})
    away = game.get("awayTeam", {})
    home_name = format_team_name(home)
    away_name = format_team_name(away)
    
    if status == "live":
        home_score = home.get("score", 0)
        away_score = away.get("score", 0)
        period = format_period(game)
        return f"🔴 {away_name} {away_score} - {home_score} {home_name} ({period}) | color=red"
    elif status == "final":
        home_score = home.get("score", 0)
        away_score = away.get("score", 0)
        return f"⚫️ {away_name} {away_score} - {home_score} {home_name} (Final)"
    else:
        game_time = format_game_time(game)
        return f"⚪️ {away_name} vs {home_name} ({game_time}) | color=#888888"


def format_dropdown(games: list[dict]) -> list[str]:
    """Format dropdown menu."""
    lines = []
    
    # Refresh button
    lines.append("Click to Refresh | refresh=true")
    lines.append("---")
    
    if not games:
        lines.append("No games today")
        return lines
    
    # Sort: live first, then final, then scheduled
    def game_sort_key(g: dict) -> tuple:
        status = get_game_status(g)
        if status == "live":
            return (0, get_remaining_seconds(g))
        elif status == "final":
            return (1, 0)
        else:
            return (2, g.get("gameTimeUTC", ""))
    
    sorted_games = sorted(games, key=game_sort_key)
    
    for game in sorted_games:
        lines.append(format_dropdown_game(game))
        
        # Add play-by-play submenu for live games
        if get_game_status(game) == "live":
            game_id = game.get("gameId", "")
            if game_id:
                actions = get_playbyplay_data(game_id)
                if actions:
                    for play_line in format_recent_plays(actions):
                        lines.append(f"--{play_line} | font=Monaco size=11")
    
    return lines


def main() -> None:
    """Main entry point."""
    # Try to fetch fresh data
    data = get_scoreboard_data()
    
    if data is None:
        # Fallback to cache
        data = load_cache()
        if data is None:
            print("🏀 Error | color=red")
            print("---")
            print("Failed to fetch data")
            print("No cached data available")
            return
    else:
        # Save to cache
        save_cache(data)
    
    # Extract games
    scoreboard_data = data.get("scoreboard", {})
    games = scoreboard_data.get("games", [])
    
    # Output menu bar
    print(format_menu_bar(games))
    
    # Output dropdown
    print("---")
    for line in format_dropdown(games):
        print(line)


if __name__ == "__main__":
    main()
