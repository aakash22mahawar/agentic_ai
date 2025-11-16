from debate_aakash.crew import Debate

def run():
    """
    Run the crew.
    """
    inputs = {
        'motion': """There needs to be strict action against white caller terrorist like "Zubair Hangargekar",
        "Dr. Shaheen Shahid" etc. """,
    }
    
    try:
        result = Debate().crew().kickoff(inputs=inputs)
        print(result.raw)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")
