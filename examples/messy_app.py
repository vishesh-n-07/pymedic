import os
import json  # unused import

PASSWORD = "supersecret123"  # hardcoded secret


def run_query(user_input):
    result = eval(user_input)  # dangerous use of eval
    return result


def broken():
    print(undefined_variable)  # referenced before assignment
