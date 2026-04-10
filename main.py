import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
import prompts
from call_function import available_functions, call_function
import sys


load_dotenv()


def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Gemini Key not found")

    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true",
                        help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part
                                                  (text=args.user_prompt)])]

    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=prompts.system_prompt, tools=[
                    available_functions]
            ),
        )

        if args.verbose:
            print("Prompt tokens: "
                  f"{response.usage_metadata.prompt_token_count}")
            print("Response tokens: "
                  f"{response.usage_metadata.candidates_token_count}")

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        function_res = []
        if response.function_calls:

            for function_call in response.function_calls:
                res = call_function(function_call=function_call,
                                    verbose=args.verbose)

                if not res.parts or res.parts[0].function_response is None:
                    raise Exception("Function call failed")

                function_res.append(res.parts[0])

                if args.verbose:
                    print(f"-> {res.parts[0].function_response.response}")

            messages.append(types.Content(role="user", parts=function_res))

        elif _ == 19 and response.function_calls:
            print("Error: Agent took to long to find a response.")
            sys.exit(1)
        else:
            print(response.text)
            return


if __name__ == "__main__":
    main()
