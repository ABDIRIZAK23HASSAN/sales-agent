# 🚗 Autonomous Multi-Purpose Sales Agent

An AI-powered dialogue-based sales agent that queries a **live vehicle inventory** to answer customer questions in natural language. Built with **OpenAI function calling**, **SQLite**, and **Python**.

---

## System Design

```
┌─────────────────────────────────────────────────────────────────────┐
│                          CLI Interface                              │
│                       (interface/cli.py)                            │
└─────────────────────────┬───────────────────────────────────────────┘
                          │  user message
                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        Sales Agent Core                             │
│                      (agent/sales_agent.py)                         │
│                                                                     │
│   conversation_history + system_prompt  →  OpenAI Chat API         │
│                                            (gpt-4o-mini)           │
│                         ┌───────────────────────────┐              │
│                         │   Tool Call Decision Loop │              │
│                         │  (function calling / auto)│              │
│                         └────────────┬──────────────┘              │
└──────────────────────────────────────┼──────────────────────────────┘
                                       │  tool calls (JSON args)
                                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        Inventory Tools                              │
│                     (tools/inventory_tools.py)                      │
│                                                                     │
│   search_inventory()      list_available_makes()                    │
│   get_vehicle_details()   list_models_for_make()                    │
│   get_price_range()                                                 │
└─────────────────────────────┬───────────────────────────────────────┘
                              │  SQL queries
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  SQLite Database (data/vehicles.db)                 │
│            5 000 listings from Craigslist Cars + Trucks             │
│       (Kaggle: austinreese/craigslist-carstrucks-data)              │
└─────────────────────────────────────────────────────────────────────┘
```

### How it works

1. **User types** a natural-language message in the CLI.  
2. **SalesAgent** appends it to `conversation_history` and calls the OpenAI Chat API with 5 custom tool schemas attached.  
3. **OpenAI decides** whether to call a tool, which tool, and what parameters to extract from the user's message.  
4. **Tool functions** execute SQL queries against `data/vehicles.db` and return structured JSON.  
5. The **agentic loop** feeds results back to the model; the model may call more tools or compose its final reply.  
6. The **final reply** is printed to the terminal and appended to `conversation_history` for multi-turn context.

### Key components

| File | Purpose |
|------|---------|
| `agent/sales_agent.py` | Core LLM agent with agentic tool-calling loop |
| `tools/inventory_tools.py` | 5 inventory query functions + OpenAI schemas |
| `interface/cli.py` | Multi-turn CLI with `/reset`, `/help`, `/quit` commands |
| `scripts/generate_sample_data.py` | Generates realistic sample dataset (or load from Kaggle) |
| `data/vehicles.db` | SQLite database (created at setup time) |
| `tests/test_inventory_tools.py` | 16 unit tests for all tool functions |

---

## Installation

### Prerequisites

- Python 3.10+
- An [OpenAI API key](https://platform.openai.com/api-keys)

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/sales-agent.git
cd sales-agent

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your API key
cp .env.example .env
# Edit .env and add your OpenAI API key:
#   OPENAI_API_KEY=sk-...

# 5. Generate the vehicle dataset
#    Option A — use the included sample generator (no Kaggle account needed):
python main.py --setup

#    Option B — use the real Kaggle dataset:
#    Download vehicles.csv from https://www.kaggle.com/datasets/austinreese/craigslist-carstrucks-data
#    Place it in data/vehicles.csv, then run:
python scripts/load_kaggle_data.py   # (see notes below)

# 6. Launch the agent
python main.py
```

### Managing API keys

Your API key is loaded from the `OPENAI_API_KEY` environment variable.  
**Never hard-code your key in source files or commit `.env` to version control.**

`.env` is already included in `.gitignore`.

---

## Usage

```
╔══════════════════════════════════════════════════════════════╗
║          🚗  Autonomous Multi-Purpose Sales Agent  🚗         ║
║                Powered by OpenAI + Live Inventory            ║
╠══════════════════════════════════════════════════════════════╣
║  Commands:                                                   ║
║    /reset   — Start a new conversation                       ║
║    /help    — Show this help message                         ║
║    /quit    — Exit                                           ║
╚══════════════════════════════════════════════════════════════╝

Type your message and press Enter. Type /quit to exit.
```

### Running tests

```bash
pip install pytest
python -m pytest tests/ -v
```

---

## Example Conversations

### Example 1 — Specific vehicle search

```
You: Do you have any blue Honda Civics under $20,000?

🤖 Agent: Great news! I found 3 blue Honda Civics under $20,000 in our inventory:

1. **2018 Honda Civic** — Blue | $14,500 | 62,000 miles | Good condition | Automatic | FWD | CA
2. **2016 Honda Civic** — Blue | $11,200 | 88,000 miles | Fair condition | Automatic | FWD | TX
3. **2019 Honda Civic** — Blue | $17,900 | 31,000 miles | Excellent condition | Automatic | FWD | FL

Would you like more details on any of these, or would you like to refine the search?
```

---

### Example 2 — Electric vehicle search

```
You: Show me electric SUVs available in California

🤖 Agent: Here are the electric SUVs we have listed in California:

1. **2023 Tesla Model Y** — White | $42,000 | 8,000 miles | Like new | AWD | CA
2. **2022 Volkswagen ID.4** — Silver | $34,500 | 15,000 miles | Excellent | AWD | CA
3. **2021 Hyundai Kona Electric** — Blue | $26,000 | 22,000 miles | Good | FWD | CA

All three have clean titles. Interested in scheduling a test drive or getting more info on any of them?
```

---

### Example 3 — Vague request with clarification

```
You: I need a cheap truck

🤖 Agent: I'd be happy to help you find an affordable truck! To narrow down the best options for you, could you let me know:
- What's your approximate budget? (e.g. under $10,000, under $20,000?)
- Do you need 4WD or is 2WD fine?
- Any preference on size — compact pickup or full-size?

You: Under $15k, 4WD would be nice

🤖 Agent: Here are 4WD pickups under $15,000 from our inventory:

1. **2012 Ford F-150** — Gray | $12,500 | 145,000 miles | Good | 4WD | TX
2. **2014 GMC Canyon** — Red | $11,000 | 98,000 miles | Good | 4WD | OH
3. **2010 Toyota Tacoma** — Silver | $14,800 | 130,000 miles | Fair | 4WD | WA

The Tacoma is near the top of your budget but Toyotas tend to hold up very well at higher mileage. Want details on any of these?
```

---

### Example 4 — Price research

```
You: What's the typical price range for a Toyota Camry?

🤖 Agent: Based on our current inventory, Toyota Camry listings range from **$4,200** to **$28,500**, with an average price of around **$14,700** across 87 listings.

Prices vary based on model year, mileage, and condition. Would you like me to narrow that down — for example, Camrys from 2018 or newer?
```

---

### Example 5 — No results found

```
You: Do you have any Lamborghinis?

🤖 Agent: Unfortunately, we don't currently have any Lamborghinis in inventory. Our selection focuses on more common makes like Toyota, Honda, Ford, Chevrolet, BMW, and others.

Would you like me to show you what high-end or luxury vehicles we do have available? I can search for BMWs, Mercedes-Benz, or Audi if you're interested in a premium option.
```

---

## Using the Real Kaggle Dataset

1. Download `vehicles.csv` from [Kaggle](https://www.kaggle.com/datasets/austinreese/craigslist-carstrucks-data)
2. Place it at `data/vehicles.csv`
3. Run:

```bash
python -c "
import pandas as pd, sqlite3
df = pd.read_csv('data/vehicles.csv')
conn = sqlite3.connect('data/vehicles.db')
df.to_sql('vehicles', conn, if_exists='replace', index=False)
conn.close()
print(f'Loaded {len(df):,} rows')
"
```

The agent will then query the real dataset automatically.

---

## Project Structure

```
sales-agent/
├── agent/
│   ├── __init__.py
│   └── sales_agent.py       # Core LLM agent with agentic loop
├── data/
│   ├── vehicles.csv         # Generated / Kaggle dataset (gitignored)
│   └── vehicles.db          # SQLite database (gitignored)
├── interface/
│   ├── __init__.py
│   └── cli.py               # Multi-turn CLI chat interface
├── scripts/
│   └── generate_sample_data.py   # Dataset generator
├── tests/
│   ├── __init__.py
│   └── test_inventory_tools.py   # 16 unit tests
├── tools/
│   ├── __init__.py
│   └── inventory_tools.py   # Tool functions + OpenAI schemas
├── .env.example             # API key template
├── .gitignore
├── main.py                  # Entry point
├── README.md
└── requirements.txt
```

---

## License

MIT License — see [LICENSE](LICENSE) for details.
