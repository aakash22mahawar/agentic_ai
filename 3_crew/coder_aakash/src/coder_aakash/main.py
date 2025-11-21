#!/usr/bin/env python
import sys
import warnings
import os
from datetime import datetime

from coder_aakash.crew import Coder

#warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# Create output directory if it doesn't exist
#os.makedirs('output', exist_ok=True)

assignment = 'Write a Python function to calculate the Fibonacci sequence up to the 10th number'

def run():
    """
    Run the crew.
    """
    inputs = {
        'assignment': assignment,
    }
    
    result = Coder().crew().kickoff(inputs=inputs)
    print(result.raw)



if __name__ == "__main__":
    run()
