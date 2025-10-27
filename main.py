import warnings
warnings.filterwarnings('ignore', message='urllib3 v2 only supports OpenSSL')

import argparse
import sys
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import get_files_info, schema_get_files_info
from functions.get_file_content import get_file_content, schema_get_file_content
from functions.write_file import write_file, schema_write_file
from functions.run_python_file import run_python_file, schema_run_python_file

def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    args = dict(function_call_part.args)
    
    # Print what we're calling
    if verbose:
        print(f"Calling function: {function_name}({args})")
    else:
        print(f" - Calling function: {function_name}")
    
    # Add working_directory to args
    args["working_directory"] = "./calculator"
    
    # Map function names to actual functions
    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "write_file": write_file,
        "run_python_file": run_python_file,
    }
    
    # Check if function exists
    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    
    # Call the function
    function_result = function_map[function_name](**args)
    
    # Return the result
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

After completing your work, provide a brief summary of what you did.
"""

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ]
)

parser = argparse.ArgumentParser(description='Chat with Gemini AI')
parser.add_argument('prompt', type=str, help='The prompt to send to the AI')
parser.add_argument('--verbose', action='store_true', help='Enable verbose output')

# Parse arguments
args = parser.parse_args()

prompt = args.prompt
verbose = args.verbose

if verbose:
    print(f"User prompt: {prompt}")

messages = [
    types.Content(role="user", parts=[types.Part(text=prompt)]),
]

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

# Loop to handle multiple function calls
max_iterations = 20
for iteration in range(max_iterations):
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash-001",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt
            ),
        )
        
        # Check if response has candidates
        if not response.candidates or len(response.candidates) == 0:
            print("No response candidates returned")
            break

        # Check if there are function calls to execute
        has_function_call = hasattr(response.candidates[0].content.parts[0], 'function_call')
        
        if has_function_call:
            # Add the assistant's function call request to messages
            messages.append(response.candidates[0].content)
        
            function_responses = []
        
            for part in response.candidates[0].content.parts:
                if hasattr(part, 'function_call') and part.function_call:
                    function_call_result = call_function(part.function_call, verbose)
                
                    # Verify the result has the expected structure
                    if not hasattr(function_call_result.parts[0], 'function_response'):
                        raise Exception("Function call did not return expected response structure")
                
                    # Print result if verbose
                    if verbose:
                        print(f"-> {function_call_result.parts[0].function_response.response}")
                
                    function_responses.append(function_call_result.parts[0])
        
            # Add function responses as a user message (only if we have responses)
            if function_responses:
                messages.append(types.Content(role="user", parts=function_responses))
        else:
            # No function calls, must be final text response
            print("Final response:")
            print(response.text)
            break
        
    except Exception as e:
        print(f"Error during iteration {iteration}: {e}")
        break

if iteration == max_iterations - 1:
    print("Reached maximum iterations without completing.")

# Only print tokens if verbose
if verbose:
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")