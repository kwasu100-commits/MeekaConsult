import argparse
import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List

DATA_FILE = Path("transactions.json")

@dataclass
class Transaction:
    id: str
    amount: float
    currency: str = "USD"
    description: str = ""
    status: str = "pending"
    created_at: str = datetime.utcnow().isoformat()
    finalized_at: str | None = None
    result: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


class TransactionAgent:
    def __init__(self, storage_file: Path = DATA_FILE):
        self.storage_file = storage_file
        self.transactions: List[Transaction] = self._load_transactions()

    def _load_transactions(self) -> List[Transaction]:
        if not self.storage_file.exists():
            return []
        data = json.loads(self.storage_file.read_text())
        return [Transaction(**item) for item in data]

    def _save_transactions(self) -> None:
        self.storage_file.write_text(json.dumps([txn.to_dict() for txn in self.transactions], indent=2))

    def create_transaction(self, amount: float, currency: str = "USD", description: str = "") -> Transaction:
        transaction = Transaction(
            id=f"txn-{len(self.transactions) + 1}-{int(datetime.utcnow().timestamp())}",
            amount=amount,
            currency=currency.upper(),
            description=description.strip() or "Auto transaction",
        )
        self.transactions.append(transaction)
        self._save_transactions()
        return transaction

    def finalize_transaction(self, transaction_id: str, result: str = "completed") -> Transaction:
        transaction = next((txn for txn in self.transactions if txn.id == transaction_id), None)
        if transaction is None:
            raise ValueError(f"Transaction not found: {transaction_id}")
        if transaction.status == "finalized":
            return transaction
        transaction.status = "finalized"
        transaction.finalized_at = datetime.utcnow().isoformat()
        transaction.result = result
        self._save_transactions()
        return transaction

    def list_transactions(self) -> List[Transaction]:
        return self.transactions

    def get_pending(self) -> List[Transaction]:
        return [txn for txn in self.transactions if txn.status != "finalized"]


def _format_transaction(transaction: Transaction) -> str:
    return json.dumps(transaction.to_dict(), indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Auto transaction agent")
    subparsers = parser.add_subparsers(dest="command", required=True)

    create_parser = subparsers.add_parser("create", help="Create a new transaction")
    create_parser.add_argument("amount", type=float, help="Transaction amount")
    create_parser.add_argument("--currency", default="USD", help="Currency code")
    create_parser.add_argument("--description", default="", help="Transaction description")

    finalize_parser = subparsers.add_parser("finalize", help="Finalize an existing transaction")
    finalize_parser.add_argument("transaction_id", help="ID of the transaction to finalize")
    finalize_parser.add_argument("--result", default="completed", help="Final result status")

    subparsers.add_parser("list", help="List all transactions")
    subparsers.add_parser("pending", help="List pending transactions")

    args = parser.parse_args()
    agent = TransactionAgent()

    if args.command == "create":
        transaction = agent.create_transaction(args.amount, args.currency, args.description)
        print(_format_transaction(transaction))
    elif args.command == "finalize":
        transaction = agent.finalize_transaction(args.transaction_id, args.result)
        print(_format_transaction(transaction))
    elif args.command == "list":
        for txn in agent.list_transactions():
            print(_format_transaction(txn))
    elif args.command == "pending":
        for txn in agent.get_pending():
            print(_format_transaction(txn))


if __name__ == "__main__":
    main()
