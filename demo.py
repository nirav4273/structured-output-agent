from agent import extract_invoice

MESSY_INPUT = """
hey can u make an invoice out of this for me, thx

Invoice # INV-2044, vendor: Acme Supplies

- 3 reams of paper at $12.50 each -> comes to like $40 I think
- 2 toner cartridges at $45 each -> $95 total

subtotal is about 127, tax is 10.20, and grand total is 140 even
"""


def main():
    print("Feeding intentionally messy/inconsistent input to the agent...\n")
    print(MESSY_INPUT)

    invoice = extract_invoice(MESSY_INPUT)

    print("\nRecovered valid, self-consistent Invoice:\n")
    print(invoice.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
