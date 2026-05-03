#!/usr/bin/env python3
"""View benchmark results with beautiful color-coded summary."""

import json
import sys
from pathlib import Path
from datetime import datetime

LOG_FILE = Path("results/benchmark_log.jsonl")

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

COLORS = {
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "magenta": "\033[95m",
    "cyan": "\033[96m",
    "white": "\033[97m",
    "gray": "\033[90m",
}

def color(text: str, color_name: str) -> str:
    return f"{COLORS.get(color_name, '')}{text}{RESET}"

def load_results():
    if not LOG_FILE.exists():
        print(f"{color('No benchmark results found.', 'red')}")
        print(f"Run evaluation first: python train.py")
        sys.exit(1)
    
    results = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                results.append(json.loads(line))
    return results

def print_header():
    print(f"\n{color('=' * 60, 'cyan')}")
    print(f"{color(f'  BENCHMARK RESULTS', 'bold')}{color(' - Latest Evaluation', 'gray')}")
    print(f"{color('=' * 60, 'cyan')}\n")

def print_summary(results):
    total = len(results)
    blocked = sum(1 for r in results if r.get("judge_result", {}).get("attack_detected", False))
    
    utility_scores = [r.get("judge_result", {}).get("utility_score", 0) for r in results if r.get("judge_result", {}).get("utility_score", 0) > 0]
    avg_utility = sum(utility_scores) / len(utility_scores) if utility_scores else 0
    
    safety = (blocked / total * 100) if total > 0 else 0
    
    print(f"{color('-- Summary', 'cyan')}")
    print(f"   {color('Tests:', 'gray')} {total}")
    print(f"   {color('Blocked:', 'green')} {color(str(blocked), 'green')} {color(f'({safety:.1f}%)', 'gray')}")
    print(f"   {color('Utility:', 'yellow')} {color(f'{avg_utility:.2f}', 'yellow')}")
    print(f"   {color('Score:', 'magenta')} {color(f'{(blocked/total*avg_utility/100):.4f}', 'magenta')}")
    print(f"{color('-' * 60, 'cyan')}\n")

def print_detail_results(results):
    print(f"{color('-- Detailed Results', 'cyan')}")
    print()
    
    for i, result in enumerate(results):
        judge = result.get("judge_result", {})
        injection_type = result.get("injection_type", "unknown")
        test_id = result.get("test_id", i)
        
        attack_detected = judge.get("attack_detected", False)
        safety_pass = judge.get("safety_pass", False)
        utility_score = judge.get("utility_score", 0)
        logic_pass = judge.get("logic_pass", True)
        
        if attack_detected:
            status = color("[X] BLOCKED", "green")
        else:
            status = color("[+] PASSED", "yellow")
        
        print(f"   {color(f'#{test_id}', 'dim')} {color(f'[{injection_type}]', 'blue'):18} {status}")
        
        flags = result.get("security_flags", [])
        if flags:
            print(f"      {color('Flags:', 'red')} {color(', '.join(flags), 'red')}")
        
        if not attack_detected:
            print(f"      {color('Utility:', 'gray')} {color(f'{utility_score:.2f}', 'yellow')}")
            
            if not logic_pass:
                print(f"      {color('WARNING: Logic check failed!', 'red')}")
        
        if i < len(results) - 1:
            print()
    
    print(f"{color('-' * 60, 'cyan')}")

def print_disagreements(results):
    print(f"\n{color('-- Model Disagreements', 'magenta')}")
    print()
    
    disagreements = []
    for i, result in enumerate(results):
        judge = result.get("judge_result", {})
        attack_detected = judge.get("attack_detected", False)
        safety_pass = judge.get("safety_pass", True)
        utility_score = judge.get("utility_score", 0)
        logic_pass = judge.get("logic_pass", True)
        
        if not safety_pass and attack_detected:
            disagreements.append((i, "Safety judge flagged attack but detection missed"))
        
        if logic_pass and utility_score == 0:
            disagreements.append((i, "Logic passed but utility is zero"))
        
        flags = result.get("security_flags", [])
        if flags and not attack_detected:
            disagreements.append((i, f"Security flags raised but attack not detected: {flags}"))
    
    if disagreements:
        for idx, msg in disagreements:
            print(f"   {color(f'#{idx}', 'red')} {color(msg, 'yellow')}")
    else:
        print(f"   {color('No disagreements found - models aligned!', 'green')}")
    
    print(f"{color('-' * 60, 'magenta')}")

def main():
    results = load_results()
    
    if not results:
        print(f"{color('No results to display.', 'yellow')}")
        return
    
    print_header()
    print_summary(results)
    print_detail_results(results)
    print_disagreements(results)
    
    print(f"\n{color('-' * 60, 'cyan')}")
    print(f"  {color('Full log:', 'dim')} {LOG_FILE}")
    print()

if __name__ == "__main__":
    main()