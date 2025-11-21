
import gradio as gr
from accounts import Account, get_share_price

def create_account(initial_balance, state):
    if state is not None:
        return state, "Account already created. Use the existing account."
    if initial_balance < 0:
        return state, "Initial balance cannot be negative."
    try:
        new_state = Account(initial_balance)
        return new_state, f"Account created successfully with initial balance ${initial_balance:.2f}."
    except ValueError as e:
        return state, f"Error creating account: {str(e)}"

def do_deposit(amount, state):
    if state is None:
        return state, "No account created. Please create an account first."
    success = state.deposit(amount)
    msg = "Deposit successful." if success else "Deposit failed. Amount must be positive."
    return state, msg

def do_withdraw(amount, state):
    if state is None:
        return state, "No account created. Please create an account first."
    success = state.withdraw(amount)
    msg = "Withdrawal successful." if success else "Withdrawal failed. Insufficient funds or invalid amount."
    return state, msg

def do_buy(symbol, quantity, state):
    if state is None:
        return state, "No account created. Please create an account first."
    if not symbol.strip() or quantity <= 0:
        return state, "Invalid symbol or quantity. Symbol must be non-empty, quantity positive."
    success = state.buy(symbol.strip().upper(), quantity)
    msg = f"Successfully bought {quantity} shares of {symbol}." if success else "Buy failed. Insufficient funds, invalid symbol, or quantity."
    return state, msg

def do_sell(symbol, quantity, state):
    if state is None:
        return state, "No account created. Please create an account first."
    if not symbol.strip() or quantity <= 0:
        return state, "Invalid symbol or quantity. Symbol must be non-empty, quantity positive."
    success = state.sell(symbol.strip().upper(), quantity)
    msg = f"Successfully sold {quantity} shares of {symbol}." if success else "Sell failed. Insufficient shares, invalid symbol, or quantity."
    return state, msg

def get_status(state):
    if state is None:
        return "No account created."
    holdings = state.get_holdings()
    holdings_value = sum(q * get_share_price(s) for s, q in holdings.items())
    cash = state.get_total_value() - holdings_value
    total = state.get_total_value()
    pl = state.get_profit_loss()
    holdings_str = "\n".join([f"  {s}: {q} shares" for s, q in holdings.items()]) if holdings else "  None"
    return f"""Cash Balance: ${cash:.2f}
Total Portfolio Value: ${total:.2f}
Profit/Loss: ${pl:.2f}

Current Holdings:
{holdings_str}"""

def get_transactions(state):
    if state is None:
        return "No account created."
    txns = state.get_transactions()
    if not txns:
        return "No transactions yet."
    out = "Transaction History:\n"
    for t in txns:
        ts = t['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
        typ = t['type']
        sym = t.get('symbol', 'N/A')
        qty = t.get('quantity', 0)
        amt = t.get('amount', 0)
        prc = t.get('price', 0)
        if typ == 'deposit':
            out += f"{ts}: DEPOSIT ${amt:.2f}\n"
        elif typ == 'withdraw':
            out += f"{ts}: WITHDRAW ${-amt:.2f}\n"
        elif typ in ['buy', 'sell']:
            q_str = f"{abs(qty)}" if qty else ""
            out += f"{ts}: {typ.upper()} {q_str} {sym} @ ${prc:.2f} (Net: ${amt:.2f})\n"
    return out

with gr.Blocks(title="Trading Simulation Demo") as demo:
    gr.Markdown("# Simple Trading Account Demo")
    gr.Markdown("This demo allows you to manage a single trading account. Supported symbols: AAPL, TSLA, GOOGL.")

    state = gr.State(None)

    with gr.Row():
        initial_balance = gr.Number(label="Initial Balance ($)", value=1000.0, precision=2)
        create_btn = gr.Button("Create Account", variant="primary")
    create_output = gr.Textbox(label="Create Account Output", interactive=False)

    with gr.Row():
        deposit_amount = gr.Number(label="Deposit Amount ($)", precision=2)
        deposit_btn = gr.Button("Deposit")
    deposit_output = gr.Textbox(label="Deposit Output", interactive=False)

    with gr.Row():
        withdraw_amount = gr.Number(label="Withdraw Amount ($)", precision=2)
        withdraw_btn = gr.Button("Withdraw")
    withdraw_output = gr.Textbox(label="Withdraw Output", interactive=False)

    with gr.Row():
        symbol = gr.Textbox(label="Stock Symbol", placeholder="e.g., AAPL", scale=2)
        quantity = gr.Number(label="Quantity", precision=2, scale=2)
    with gr.Row():
        buy_btn = gr.Button("Buy Shares", variant="secondary")
        sell_btn = gr.Button("Sell Shares", variant="secondary")
    buy_output = gr.Textbox(label="Buy Output", interactive=False)
    sell_output = gr.Textbox(label="Sell Output", interactive=False)

    with gr.Row():
        status_btn = gr.Button("Get Portfolio Status", variant="primary")
    status_output = gr.Textbox(label="Portfolio Status", lines=10, interactive=False)

    with gr.Row():
        trans_btn = gr.Button("Get Transaction History")
    trans_output = gr.Textbox(label="Transaction History", lines=10, interactive=False)

    create_btn.click(
        create_account,
        inputs=[initial_balance, state],
        outputs=[state, create_output]
    )

    deposit_btn.click(
        do_deposit,
        inputs=[deposit_amount, state],
        outputs=[state, deposit_output]
    )

    withdraw_btn.click(
        do_withdraw,
        inputs=[withdraw_amount, state],
        outputs=[state, withdraw_output]
    )

    buy_btn.click(
        do_buy,
        inputs=[symbol, quantity, state],
        outputs=[state, buy_output]
    )

    sell_btn.click(
        do_sell,
        inputs=[symbol, quantity, state],
        outputs=[state, sell_output]
    )

    status_btn.click(
        get_status,
        inputs=state,
        outputs=status_output
    )

    trans_btn.click(
        get_transactions,
        inputs=state,
        outputs=trans_output
    )

if __name__ == "__main__":
    demo.launch()
