#!/usr/bin/env python3
"""
Minimal test to check if event handlers are working
"""

import asyncio
from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widgets import Header, Input, Button, Static


class TestApp(App):
    """Test app to verify event handling"""

    def compose(self) -> ComposeResult:
        """Create child widgets for the app"""
        yield Header()
        
        with Container(id="input_container"):
            yield Input(
                placeholder="Enter your question...",
                id="input_field"
            )
            yield Button("Send", variant="primary", id="send_button")
            
        yield Static("Status: Waiting for input", id="status")

    def on_mount(self) -> None:
        """Called when the app is mounted"""
        self.input_field = self.query_one("#input_field", Input)
        self.send_button = self.query_one("#send_button", Button)
        self.status = self.query_one("#status", Static)
        
        # Set focus properties explicitly
        self.input_field.can_focus = True
        self.send_button.can_focus = True
        
        # Focus the input field
        self.input_field.focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle input submission"""
        self.status.update("Status: Input submitted triggered!")
        self.handle_send_request()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press"""
        self.status.update(f"Status: Button {event.button.id} pressed!")
        if event.button.id == "send_button":
            self.handle_send_request()

    def handle_send_request(self) -> None:
        """Handle sending the request"""

        prompt = self.input_field.value.strip()

        if not prompt:
            self.status.update("Status: No prompt entered")
            return

        # Clear the input field
        self.input_field.value = ""

        # Simulate processing
        self.status.update(f"Status: Processed: {prompt[:30]}...")


def main():
    """Main entry point"""
    app = TestApp()
    app.run()


if __name__ == "__main__":
    main()