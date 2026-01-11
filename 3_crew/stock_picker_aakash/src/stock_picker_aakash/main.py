import os
from datetime import datetime as dt
from stock_picker_aakash.crew import StockPicker

# Create output directory if it doesn't exist
os.makedirs('output', exist_ok=True)

def run():
    """
    Run the crew.
    """
    inputs = {
        'sector': 'Technology',
        "current_date": str(dt.now())
    }

    
    try:
        result = StockPicker().crew().kickoff(inputs=inputs)
        print(result.raw)
        print('*' * 100)
        print('Reports have been generated as well')
        
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")