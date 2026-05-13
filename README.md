# MeekaConsult
A simple transaction agent that creates transactions, finalizes them, and keeps record in `transactions.json`.

## Usage

Run the agent from the workspace root:

```bash
python transaction_agent.py create 100 --currency USD --description "Auto payment"
python transaction_agent.py list
python transaction_agent.py finalize txn-1-<timestamp>
python transaction_agent.py pending
```

## Files

- `transaction_agent.py` — agent logic for create/finalize/list operations
- `transactions.json` — stored transaction history (created after use)
