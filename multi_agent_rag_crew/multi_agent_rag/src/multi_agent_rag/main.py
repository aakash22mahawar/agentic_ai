#!/usr/bin/env python
# main.py
import os
import glob
import warnings
from multi_agent_rag.crew import MovieRagCrew

# Suppress warnings
warnings.filterwarnings("ignore")

# Ensure outputs folder exists
os.makedirs("output", exist_ok=True)

def run():
    """
    Run the Movie Metadata RAG Crew.
    """
    # Example user query
    inputs = {
        "query": "Top Action movies from year 2012 to 2014"
    }

    try:
        # Kick off the crew
        result = MovieRagCrew().crew().kickoff(inputs=inputs)

        # Print raw output
        print(result.raw)
        print("*" * 200)
        print("Movie report and visualizations have been generated")

    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")

if __name__ == "__main__":
    run()
