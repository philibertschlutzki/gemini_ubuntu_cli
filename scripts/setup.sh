#!/bin/bash
set -e

echo "🚀 Setting up Ubuntu CLI Gemini Controller"

# Check Python version
python_version=$(python3 --version | cut -d' ' -f2)
# Simply check if 3.10 is substring or use sort.
# A simple check:
if [[ $(echo "$python_version" | cut -d. -f2) -lt 10 ]]; then
    echo "⚠️  Warning: Python 3.10+ recommended (found $python_version)"
fi

# Create directories
mkdir -p logs data
touch logs/.gitkeep
echo '[]' > data/command_history.json
echo '[]' > data/feedback_log.json
echo '{}' > data/cache.json
echo '{}' > data/rate_limit_state.json

# Install dependencies
pip install -r requirements.txt

# Copy .env.example to .env
if [ ! -f .env ]; then
    cp config/example.env .env
    echo "⚠️  Created .env file - please edit with your GOOGLE_API_KEY"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your GOOGLE_API_KEY"
echo "2. Run: python -m src.main"
echo "3. Open: http://localhost:8000/docs"
