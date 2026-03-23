# Browser Automation Demo with Claude

A complete reference implementation for building browser automation with Claude using Playwright. This demo provides a containerized FastAPI backend with a simple HTML/JS frontend, showcasing how to give Claude the ability to navigate websites, interact with DOM elements, extract content, and fill forms.

## What's New

- **Replaced Streamlit with FastAPI**: Modern, high-performance backend API
- **Real-time progress via WebSocket**: Get live updates during browser operations
- **Improved session management**: Support for multiple concurrent sessions
- **Database persistence**: Chat history is stored in SQLite/PostgreSQL
- **Simplified frontend**: Clean, responsive HTML/JS interface
- **Enhanced VNC integration**: Direct VNC connection from the frontend

## Overview

This demo implements a custom browser tool that enables Claude to interact with web browsers. It provides:

- **DOM access**: Read page structure with element references
- **Navigation control**: Browse URLs and manage browser history
- **Form manipulation**: Directly set form input values
- **Text extraction**: Get all text content from pages
- **Element targeting**: Interact with elements via ref or coordinate parameters
- **Smart scrolling**: Scroll to specific elements or in specific directions
- **Page search**: Find and highlight text on pages
- **Visual capture**: Take screenshots and capture zoomed regions

### Advantages Over Coordinate-Based Automation

- **Reliability**: Element-based targeting via the `ref` parameter works across different screen sizes and layouts, unlike pixel coordinates that break when windows resize
- **Direct DOM manipulation**: Provides structured visibility into page elements and their properties, enabling precise interactions with dynamic content, hidden elements, and complex web applications
- **Web-specific actions**: Built-in support for navigation, text extraction, and form completion

## Quick Start

### Option 1: Local Development (No Docker)

#### Prerequisites

- Python 3.11+
- Anthropic API key
- Playwright browsers

#### Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ouyangtn/brower-use-demo.git
   cd brower-use-demo
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   playwright install
   ```

3. **Start the server**:
   ```bash
   uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
   ```

4. **Access the interface**:
   - **Main UI**: http://localhost:8080

### Option 2: Docker Compose

#### Prerequisites

- Docker and Docker Compose installed on your system
- Anthropic API key

#### Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ouyangtn/brower-use-demo.git
   cd brower-use-demo
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env file and add your ANTHROPIC_API_KEY
   ```

   The display resolution is set to 1920x1080 (16:9) for optimal coordinate accuracy.
   - See `.env.example` for more options and coordinate scaling details

3. **Running with Docker Compose**:

   ```bash
   # For production use:
   docker-compose up --build

   # For development with file watching (auto-sync changes):
   docker-compose up --build --watch
   ```

4. **Access the interfaces**:
   - **Main UI**: http://localhost:8080
   - **NoVNC Browser View**: http://localhost:6080 (see the browser)
   - **VNC**: Connect any VNC client to localhost:5900

https://github.com/user-attachments/assets/4fb72078-6902-4b63-bcd1-5f2c4cd60582

## Usage Examples

Once the demo is running, follow these steps to test the browser automation:

1. **Create a session**:
   - Enter your Anthropic API key in the input field
   - Click "Create Session" button

2. **Send test messages**:
   Try these prompts in the chat input field:
   - "Navigate to news.ycombinator.com and tell me the top 3 stories"
   - "Go to anthropic.com and search for 'Claude AI'"
   - "Visit wikipedia.org and find information about artificial intelligence"
   - "Navigate to github.com and search for 'playwright'"

3. **View browser actions**:
   - Click "Connect VNC" button to see the browser in real-time
   - Watch the chat area for progress updates

4. **End session**:
   - Click "End Session" button when you're done

Note that the current Playwright implementation may hit CAPTCHAs when searching Google.com. To avoid this, we recommend that you specify the website in the prompt (e.g., navigate to Anthropic.com and search for x).

## Safety Considerations

Browser automation poses unique risks that are distinct from standard API features or chat interfaces. These risks are heightened when using the tool to interact with the internet. To minimize risks, consider taking precautions such as:

1. Run the browser in an isolated virtual machine or container environment with minimal privileges to prevent direct system attacks or accidents.
2. Avoid giving the model access to sensitive data, such as account login information, to prevent information theft.
3. Consider an allowlist of domains to reduce exposure to malicious content.
4. Ask a human to confirm decisions that may result in meaningful real-world consequences as well as any tasks requiring affirmative consent, such as accepting cookies, executing financial transactions, or agreeing to terms of service.

In some circumstances, Claude will follow commands found in content even if it conflicts with the user's instructions. For example, instructions on webpages or contained in images may override user instructions or cause Claude to make mistakes. We suggest taking precautions to isolate Claude from sensitive data and actions to avoid risks related to prompt injection.

Finally, please inform end users of relevant risks and obtain their consent prior to enabling browser automation in your own products.

This demo runs a browser in a containerized environment. While isolated, please note:

- **Don't enter personal credentials or sensitive information** - This is a demonstration tool
- **Be cautious about the websites you visit** - Some sites may have anti-automation measures
- **Not for production use** - This demo is for learning and development purposes only

## Implementation Reference

This demo shows how to build browser automation with Claude using Playwright. All browser actions (navigate, click, type, scroll, form_input, etc.) are implemented as methods in [browser.py](browser_use_demo/tools/browser.py) using Playwright's async API.

### Key Files

- **[browser.py](browser_use_demo/tools/browser.py)** - Main tool with all browser actions
- **[loop.py](browser_use_demo/loop.py)** - Sampling loop for API calls and response handling
- **[app/main.py](app/main.py)** - FastAPI backend with API endpoints
- **[app/models.py](app/models.py)** - Database models for sessions and messages
- **[app/schemas.py](app/schemas.py)** - Pydantic schemas for request/response validation
- **[app/browser_manager.py](app/browser_manager.py)** - Browser instance management
- **[app/websocket_manager.py](app/websocket_manager.py)** - WebSocket connection management
- **[app/vnc_manager.py](app/vnc_manager.py)** - VNC server management
- **[app/static/index.html](app/static/index.html)** - Frontend HTML/JS interface
- **[browser_tool_utils/](browser_use_demo/browser_tool_utils/)** - JavaScript utilities for DOM extraction, element finding, and form manipulation

### Core Patterns

**Element references:** JavaScript utilities generate `ref` identifiers for reliable element targeting across screen sizes (replacing brittle pixel coordinates).

**Tool setup:**
```python
browser_tool = BrowserTool()

def to_params(self):
    return {
        "name": "browser",
        "description": BROWSER_TOOL_DESCRIPTION,
        "input_schema": BROWSER_TOOL_INPUT_SCHEMA,
    }
```

### Coordinate Scaling

The browser tools implementation includes automatic coordinate scaling to ensure accurate interactions:

**How it works:**
- The browser viewport is fixed at 1920x1080 (16:9 aspect ratio)
- Claude processes screenshots at 1456x819 pixels for 16:9 aspect ratio (see [documentation](https://docs.claude.com/en/docs/build-with-claude/vision#evaluate-image-size))
- The browser tool automatically scales coordinates from Claude's processed resolution (1456x819) to the actual viewport (1920x1080)
- This ensures clicks and interactions happen at the correct locations

See `browser_use_demo/tools/coordinate_scaling.py` for the implementation.

This demo uses a custom tool definition with an explicit input schema, giving you full control over the tool interface. The `BROWSER_TOOL_DESCRIPTION` and `BROWSER_TOOL_INPUT_SCHEMA` constants in [browser.py](browser_use_demo/tools/browser.py) provide a complete example you can use as a starting point for your own browser automation tools.


### Modifying & Using as a Template

**To modify this demo:**
1. Edit `browser_use_demo/tools/browser.py` to add features or change behavior
2. Rebuild the Docker image (volume mount allows live Python code updates)

**To use as a template for your own project:**
1. Copy [browser.py](browser_use_demo/tools/browser.py) and [browser_tool_utils/](browser_use_demo/browser_tool_utils/)
2. Adapt [loop.py](browser_use_demo/loop.py) for your API integration
3. Build your UI or use [streamlit.py](browser_use_demo/streamlit.py) as a starting point

## Architecture

```
┌──────────────────────────────────┐
│     Docker Container              │
│                                   │
│  ┌─────────────────────────────┐ │
│  │   HTML/JS Frontend          │ │  ← User interacts here
│  └──────────┬──────────────────┘ │
│             │                     │
│  ┌──────────▼──────────────────┐ │
│  │   FastAPI Backend           │ │  ← API endpoints & WebSocket
│  └──────────┬──────────────────┘ │
│             │                     │
│  ┌──────────▼──────────────────┐ │
│  │  Claude API + Browser Tool  │ │  ← Claude controls browser
│  └──────────┬──────────────────┘ │
│             │                     │
│  ┌──────────▼──────────────────┐ │
│  │   Playwright + Chromium     │ │  ← Browser automation
│  └──────────┬──────────────────┘ │
│             │                     │
│  ┌──────────▼──────────────────┐ │
│  │   XVFB Virtual Display      │ │  ← Virtual display
│  └──────────┬──────────────────┘ │
│             │                     │
│  ┌──────────▼──────────────────┐ │
│  │   VNC/NoVNC Server          │ │  ← Visual access
│  └──────────┬──────────────────┘ │
│             │                     │
│  ┌──────────▼──────────────────┐ │
│  │   SQLite/PostgreSQL         │ │  ← Data persistence
│  └─────────────────────────────┘ │
└──────────────────────────────────┘
```

## How Browser Automation Differs from Computer Use

This browser automation demo is specifically optimized for web automation with DOM-aware features like element targeting, page reading, and form manipulation. While it shares many capabilities with the [computer use demo](../computer-use-demo), browser automation adds web-specific actions and the ability to target elements by reference instead of just coordinates. Computer use provides general desktop control for any application, while browser automation focuses exclusively on browser-based tasks.

### Actions Unique to Browser Automation

These web-specific actions are not available in computer use:

- **navigate**: Navigate to URL or use "back"/"forward" for history (requires text)
- **read_page**: Get DOM tree with element refs; use text="interactive" to filter
- **get_page_text**: Extract all text content from the page
- **find**: Search for text and highlight matches (requires text)
- **form_input**: Set form element value directly (requires ref and value)
- **scroll_to**: Scroll element into view (requires ref)
- **execute_js**: Run JavaScript code in page context (requires text with JS code)

### Actions Shared with Computer Use

These actions work similarly to their computer use counterparts. The key difference is that browser automation allows targeting by element reference (`ref`) as an alternative to coordinates:

**Mouse Actions** (accept either `ref` or `coordinate`):
- **left_click**, **right_click**, **middle_click**, **double_click**, **triple_click**
- **hover**: Move cursor without clicking (for tooltips, dropdowns)
- **left_click_drag**: Drag from start_coordinate to coordinate
- **left_mouse_down**, **left_mouse_up**: Fine-grained mouse control

**Keyboard Actions**:
- **type**: Type text at cursor (requires text)
- **key**: Press key or combination (requires text)
- **hold_key**: Hold key for duration (requires text and duration)

**Other**:
- **screenshot**: Capture current viewport
- **scroll**: Scroll in direction (requires scroll_direction, scroll_amount, coordinate)
- **zoom**: Zoomed screenshot of region (requires region: x1, y1, x2, y2)
- **wait**: Wait for duration in seconds (requires duration, 0-100)

### Computer Use Actions Not Included

These desktop-level actions from computer use are not in this browser demo:

- **cursor_position**: Get current (x, y) pixel coordinate of cursor

This is less relevant for browser automation since the `ref` parameter provides reliable element-based targeting, replacing the need for cursor tracking. Note that `hover` provides similar functionality to `mouse_move` for triggering hover states.


## Troubleshooting

**Browser not visible?**
- Check that port 6080 is accessible
- Try refreshing the NoVNC page
- Ensure Docker has sufficient resources allocated

**API errors?**
- Verify your Anthropic API key is set correctly
- Check you're using a compatible model (Claude 4.5 models: claude-sonnet-4-5-20250929, claude-opus-4-5-20251101, or claude-haiku-4-5-20251001)

**Browser actions failing?**
- Some websites may have anti-automation measures
- Try simpler websites first to test functionality
- Check the browser view to see what's happening

## Attribution

This software includes components from Microsoft Playwright. See the [NOTICE](NOTICE) file for details.

## Credits

Built with:
- [Anthropic Claude API](https://www.anthropic.com)
- [Playwright](https://playwright.dev)
- [Streamlit](https://streamlit.io)
- [NoVNC](https://novnc.com)
