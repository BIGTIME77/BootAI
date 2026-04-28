import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import *
from functions.call_function import *
load_dotenv()




api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("API key not found")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="BootAI")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
parser.add_argument("user_prompt", type=str, help="Describe a user prompt after explaining that they did not enter one")
args = parser.parse_args()
# Now we can access `args.user_prompt`

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

def main():
    for _ in range(20):
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt),
    )
        
        if response.usage_metadata is None:
            raise RuntimeError("failed API request")

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        

    # main response
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)
        if response.function_calls:
            function_results = []
            for item in response.function_calls:
                function_call_result = call_function(item)
                if function_call_result.parts == []:
                    raise Exception("empty parts list")
                if not function_call_result.parts[0].function_response:
                    raise Exception("no function response object")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("no function result")
                function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_results))
        else:
            print(response.text)
            break
    else:
        print("too many iterations")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
