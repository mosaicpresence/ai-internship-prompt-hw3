#!/usr/bin/env python3
"""
Simple script to call GPT endpoint using OpenAI client.
Loads API key from .env file.
Accepts large text input from command-line arguments, files, or stdin.
"""

import os
import sys
import argparse
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()

def read_input(input_source):
    """
    Read input text from various sources.
    
    Args:
        input_source: Can be:
            - A file path (string starting with '@' or a file path)
            - '-' for stdin
            - A string of text directly
            - None for default behavior
    
    Returns:
        str: The input text
    """
    if input_source is None:
        # Default behavior - return JSON format request
        return "Please provide the response in JSON format."
    
    # Check if it's a file path (starts with @ or is a file path)
    if input_source.startswith('@'):
        file_path = input_source[1:]
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            print(f"Error: File '{file_path}' not found.", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file '{file_path}': {e}", file=sys.stderr)
            sys.exit(1)
    
    # Check if it's stdin
    if input_source == '-':
        try:
            return sys.stdin.read()
        except Exception as e:
            print(f"Error reading from stdin: {e}", file=sys.stderr)
            sys.exit(1)
    
    # Check if it's a file path (not starting with @)
    if os.path.isfile(input_source):
        try:
            with open(input_source, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading file '{input_source}': {e}", file=sys.stderr)
            sys.exit(1)
    
    # Otherwise, treat it as direct text input
    return input_source

def main():
    parser = argparse.ArgumentParser(
        description='Call GPT endpoint with text input',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use default input
  python call_gpt_endpoint.py
  
  # Pass text directly
  python call_gpt_endpoint.py "Your text here"
  
  # Read from file
  python call_gpt_endpoint.py @input.txt
  python call_gpt_endpoint.py input.txt
  
  # Read from stdin
  echo "Your text" | python call_gpt_endpoint.py -
  cat large_file.txt | python call_gpt_endpoint.py -
        """
    )
    
    parser.add_argument(
        'input',
        nargs='?',
        default=None,
        help='Input text, file path (use @filename or just filename), or "-" for stdin'
    )
    
    parser.add_argument(
        '--prompt-id',
        default='pmpt_69289cbb87c08195b55befca4508dd5203855ffdbcb9be67',
        help='Prompt ID to use (default: pmpt_69289cbb87c08195b55befca4508dd5203855ffdbcb9be67)'
    )
    
    parser.add_argument(
        '--version',
        default='1',
        help='Prompt version (default: 1)'
    )
    
    args = parser.parse_args()
    
    # Read input text
    input_text = read_input(args.input)
    
    if not input_text:
        print("Warning: No input text provided, using default.", file=sys.stderr)
        input_text = "Please provide the response in JSON format."
    
    print(f"Input length: {len(input_text)} characters", file=sys.stderr)
    
    # Initialize the OpenAI client
    client = OpenAI()
    
    try:
        # Create a response using the prompt ID
        # Note: The prompt requires "json" in the input for JSON format output
        # If input doesn't contain "json", append it
        if "json" not in input_text.lower():
            input_text = input_text + "\n\nPlease provide the response in JSON format."
        
        response = client.responses.create(
            prompt={
                "id": args.prompt_id,
                "version": args.version
            },
            input=input_text
        )
        
        # Print the response
        print("Response received:")
        print(response)
        
        return response
        
    except Exception as e:
        print(f"Error calling endpoint: {e}", file=sys.stderr)
        raise

if __name__ == "__main__":
    main()

