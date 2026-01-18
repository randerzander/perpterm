#!/usr/bin/env python3
"""
PerpTerm - A Rich/Textual Terminal Interface for Perplexity API
"""

import os
import asyncio
from typing import Dict, Any

import httpx
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.spinner import Spinner
from textual import events
from textual.app import App, ComposeResult
from textual.containers import Container, ScrollableContainer
from textual.widgets import Header, Footer, Input, Static, Button


# Load environment variables from .env file if present
load_dotenv()


class PerplexityAPI:
    """Class to handle Perplexity API calls"""
    
    def __init__(self):
        self.api_key = os.getenv("PERPLEXITY_API_KEY") or os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("PERPLEXITY_BASE_URL", "https://api.perplexity.ai")
        
        if not self.api_key:
            raise ValueError("PERPLEXITY_API_KEY or OPENAI_API_KEY environment variable not set")
    
    async def call_api(self, prompt: str, model: str = "sonar") -> Dict[str, Any]:
        """
        Call the Perplexity API with the given prompt
        
        Args:
            prompt: The user's query
            model: The model to use (default: sonar-small-chat)
            
        Returns:
            Dictionary containing the API response
        """
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 1000,
            "temperature": 0.7
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                raise Exception(f"API Error: {response.status_code} - {response.text}")


class LoadingIndicator(Static):
    """Widget to show loading state"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.spinner = Spinner("dots", style="status.info")
        self.update_loading_state(False)

    def update_loading_state(self, is_loading: bool):
        if is_loading:
            self.update(self.spinner)
            self.visible = True
        else:
            self.visible = False


class ResponseDisplay(ScrollableContainer):
    """Widget to display API responses"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.responses = []
    
    def add_response(self, prompt: str, response: str):
        """Add a new response to the display"""
        from textual.widgets import Static

        # Create a static widget with the user's prompt
        prompt_widget = Static(
            f"[bold blue]Prompt:[/bold blue]\n{prompt}",
            classes="prompt-widget"
        )
        prompt_widget.styles.border = ("solid", "blue")

        # Create a static widget with the AI's response
        response_widget = Static(
            f"[bold green]Response:[/bold green]\n{response}",
            classes="response-widget"
        )
        response_widget.styles.border = ("solid", "green")

        # Add both widgets to the container
        self.mount(prompt_widget)
        self.mount(response_widget)

        # Scroll to the bottom
        self.scroll_end(animate=False)


class PerplexityApp(App):
    """Main application class"""

    # Allow Ctrl+C to quit the application
    BINDINGS = [
        ("ctrl+c", "quit", "Quit"),
    ]
    
    TITLE = "PerpTerm - Perplexity Terminal Client"
    SUB_TITLE = "Ask anything and get answers from Perplexity AI"
    
    CSS = """
    Screen {
        layout: vertical;
    }

    #input_container {
        height: auto;
        dock: bottom;
        layout: horizontal;
        margin: 1 1 0 1;
    }

    #input_field {
        width: 1fr;
        height: 3;
    }

    #send_button {
        width: 12;
        height: 3;
        margin-left: 1;
    }

    #loading_indicator {
        dock: top;
        height: 1;
        margin: 0 1 0 1;
    }

    #response_display {
        height: 1fr;
        margin: 1 1 0 1;
    }

    #model_selector {
        width: 20;
        height: 3;
        margin-right: 1;
    }
    """
    
    def compose(self) -> ComposeResult:
        """Create child widgets for the app"""
        yield Header()

        yield LoadingIndicator(id="loading_indicator")

        yield ResponseDisplay(id="response_display")

        with Container(id="input_container"):
            yield Input(
                placeholder="Enter your question for Perplexity...",
                id="input_field"
            )
            yield Button("Send", variant="primary", id="send_button")
    
    def on_mount(self) -> None:
        """Called when the app is mounted"""
        # Log app initialization
        self.log_message("App mounted - initializing widgets")

        # Initialize API client first
        self.api_client = PerplexityAPI()

        # Query widgets
        self.loading_indicator = self.query_one("#loading_indicator", LoadingIndicator)
        self.response_display = self.query_one("#response_display", ResponseDisplay)
        self.input_field = self.query_one("#input_field", Input)
        self.send_button = self.query_one("#send_button", Button)

        # Configure widgets for proper interaction
        self.input_field.can_focus = True
        self.send_button.can_focus = True

        # Enable the input field and button (in case they were disabled)
        self.input_field.disabled = False
        self.send_button.disabled = False

        # Focus the input field
        self.input_field.focus()

        # Log successful initialization
        self.log_message("App initialization complete - widgets ready")
    
    def log_message(self, message: str):
        """Log a message to the debug log file"""
        from datetime import datetime
        import os
        log_path = os.path.join(os.getcwd(), "debug.log")
        with open(log_path, "a") as f:
            f.write(f"{datetime.now()}: {message}\n")

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle input submission"""
        try:
            # Log to file
            self.log_message("Enter key pressed - processing request")

            # Call the async method directly since this is now async
            await self.handle_send_request()
        except Exception as e:
            self.log_message(f"Error in on_input_submitted: {str(e)}")
            import traceback
            self.log_message(f"Traceback: {traceback.format_exc()}")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press"""
        try:
            if event.button.id == "send_button":
                # Log to file
                self.log_message("Send button clicked - processing request")

                # Call the async method directly since this is now async
                await self.handle_send_request()
        except Exception as e:
            self.log_message(f"Error in on_button_pressed: {str(e)}")
            import traceback
            self.log_message(f"Traceback: {traceback.format_exc()}")
    
    async def handle_send_request(self) -> None:
        """Handle sending the request to the API"""
        self.log_message("handle_send_request started")

        # Additional logging to see if this method is reached
        self.log_message("Inside handle_send_request method - proceeding with request")

        try:
            prompt = self.input_field.value.strip()
            self.log_message(f"Prompt retrieved: {prompt[:50]}...")

            if not prompt:
                self.log_message("No prompt, returning early")
                return

            # Clear the input field
            self.input_field.value = ""
            self.log_message("Input field cleared")

            # Show loading indicator
            self.loading_indicator.update_loading_state(True)
            self.log_message("Loading indicator shown")

            try:
                # Disable input during API call
                self.input_field.disabled = True
                self.send_button.disabled = True
                self.log_message("Input fields disabled")

                # Call the API with a timeout
                import asyncio
                try:
                    self.log_message("Making API call to Perplexity...")
                    response_data = await asyncio.wait_for(self.api_client.call_api(prompt), timeout=20.0)
                    self.log_message("API call completed successfully")

                    # Extract the response content
                    choices = response_data.get("choices", [])
                    if choices:
                        content = choices[0].get("message", {}).get("content", "No response content")
                    else:
                        content = "No response received"

                    self.log_message("Processing response content")

                    # Add the prompt and response to the display
                    self.response_display.add_response(prompt, content)
                    self.log_message("Response added to display")

                except asyncio.TimeoutError:
                    self.log_message("API call timed out after 20 seconds")

                    self.response_display.add_response("SYSTEM", "[red]API call timed out after 20 seconds[/red]")
                    return

            except Exception as api_error:
                self.log_message(f"API Error: {str(api_error)}")

                # Display error message
                error_msg = f"[red]API Error:[/red] {str(api_error)}"
                self.response_display.add_response(prompt, error_msg)

        except Exception as e:
            self.log_message(f"General Error: {str(e)}")

            # Fallback error display
            try:
                prompt = getattr(self, 'input_field', None)
                if prompt:
                    prompt_val = prompt.value if hasattr(prompt, 'value') else "unknown"
                    error_msg = f"[red]General Error:[/red] {str(e)}"
                    self.response_display.add_response(prompt_val, error_msg)
            except:
                pass

        finally:
            try:
                # Hide loading indicator
                self.loading_indicator.update_loading_state(False)
                self.log_message("Loading indicator hidden")

                # Re-enable input
                self.input_field.disabled = False
                self.send_button.disabled = False
                self.log_message("Input fields re-enabled")

                # Focus the input field again
                self.input_field.focus()
                self.log_message("Input field focused")
            except Exception as final_error:
                self.log_message(f"Error in finally block: {str(final_error)}")


def main():
    """Main entry point"""
    app = PerplexityApp()
    app.run()


if __name__ == "__main__":
    main()