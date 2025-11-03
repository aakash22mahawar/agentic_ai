from aakash_crew.crew import MyAwesomeCrew

def run():
    my_crew = MyAwesomeCrew()
    result = my_crew.crew().kickoff()
    print(result)

if __name__ == "__main__":
    run()