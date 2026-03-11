#!/bin/bash
cd "$(dirname "$0")"
python3 main.py >> logs/bot.log 2>&1 