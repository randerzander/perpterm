#!/usr/bin/env python3
"""
Debug script to test event handling in Perplexity App
"""

import inspect
from perplexity_app import PerplexityApp

# Create the app instance
app = PerplexityApp()

# Print the event handlers to see if they're registered
print("Available methods:")
methods = [method for method in dir(app) if method.startswith('on_')]
for method in methods:
    print(f"  - {method}")

print("\nEvent handlers that should be active:")
print("- on_input_submitted: Should handle Enter key in input field")
print("- on_button_pressed: Should handle button clicks")

# Check if the methods have the correct signature
if hasattr(app, 'on_input_submitted'):
    sig = inspect.signature(app.on_input_submitted)
    print(f"\non_input_submitted signature: {sig}")

if hasattr(app, 'on_button_pressed'):
    sig = inspect.signature(app.on_button_pressed)
    print(f"on_button_pressed signature: {sig}")

# Run the app
if __name__ == "__main__":
    print("\nStarting app...")
    app.run()