import argparse


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--num-trials", type=int, default=1)

    parser.add_argument(
        "--model",
        type=str,
        help="The model to use for the agent",
    )

    parser.add_argument(
        "--agent-strategy",
        type=str,
        default="tool-calling",
        choices=["tool-calling", "reflexion", "rag", "reminder"],
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="The sampling temperature for the action model",
    )
    parser.add_argument("--max-num-steps", type=int, default=20, help="The max steps of an agent.")
    
    
    parser.add_argument("--task-path", type=str, help="The path (json file) of task.")
    parser.add_argument("--trajectory-dir", type=str, default=None, help="The dir (json file) of last trajectory. Only use for Reflexion")

    parser.add_argument("--task-domain", type=str, choices=["food", "commute", "travel", "entertainment"], help="The domain of the task.")
    parser.add_argument("--start-index", type=int, default=0)
    parser.add_argument("--end-index", type=int, default=-1, help="Run all tasks if -1")
    parser.add_argument("--task-ids", type=int, nargs="+", help="(Optional) run only the tasks with the given IDs")
    parser.add_argument("--log-dir", type=str, default="./results")
    parser.add_argument(
        "--max-concurrency",
        type=int,
        default=1,
        help="Number of tasks to run in parallel",
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument('--shuffle', action='store_true', help='Shuffle the dataset')

    # parser.add_argument("--few-shot-displays-path", type=str, help="Path to a jsonlines file containing few shot displays")
    args = parser.parse_args()

    return args