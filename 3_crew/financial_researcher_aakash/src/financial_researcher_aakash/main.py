#!/usr/bin/env python
# src/financial_researcher/main.py
import os
from financial_researcher_aakash.crew import ResearchCrew

# Create output directory if it doesn't exist
os.makedirs('output', exist_ok=True)

def run():
    """
    Run the crew.
    """
    inputs = {
        'company':  "Keysight Technologies"
    }
    
    try:
        result = ResearchCrew().crew().kickoff(inputs=inputs)
        print(result.raw)
        print('*' * 100)
        print('Reports have been generated as well')
        
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")
