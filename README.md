# LLM-Controlled Robot

*Updated: Dec. 19, 2026*

This repository contains the robot code used in our HRI ’27 paper. Study data, data analysis code, questionnaires, and interview questions are available on [OSF](https://osf.io/b2wjy/).

> **Who Am I Interacting With? User Perceptions of Robots That Are Controlled by Large Language Models**

### Citation

> Justin Chenjia Zhang, Teresa Flanagan, and Sarah Sebo. 2027. Who Am I Interacting With? User Perceptions of Robots That Are Controlled by Large Language Models. In *Proceedings of the 2027 ACM/IEEE International Conference on Human-Robot Interaction (HRI ’27)*, March 8–12, 2027, Santa Clara, CA, USA. ACM, New York, NY, USA, 10 pages. https://doi.org/10.1145/3833868.3874476

# Instructions for Running the Code on macOS

We used Python 3.13.5 and the [Misty Python SDK](https://github.com/MistyCommunity/Python-SDK) to control a Misty II robot.

### Setup

1. Clone this repository

   ```bash
   git clone https://github.com/SeboLab/LLM-Controlled_Robot.git
   cd LLM-Controlled_Robot
   ```

2. Install Python 3.13 and FFmpeg if needed. You can install both with [Homebrew](https://brew.sh/).

   ```bash
   brew install python@3.13 ffmpeg
   ```

3. Create a virtual environment, then install the dependencies listed in `req.txt`.

   ```bash
   python3.13 -m venv venv
   source venv/bin/activate
   python -m pip install -r req.txt
   ```

4. Clone the Misty Python SDK into the repository.

   ```bash
   git clone https://github.com/MistyCommunity/Python-SDK.git Python-SDK
   ```

5. Connect your computer and Misty to the same network. In [`main.py`, line 82](main.py#L82), replace the value of `self.misty_ip_address` with your robot’s IP address.

6. Create a file named `.env` in the same directory as `main.py`. Add your API keys for Gemini, OpenAI, and Rev AI.

   ```dotenv
   GEMINI_KEY=your_gemini_api_key
   OPENAI_KEY=your_openai_api_key
   REVAI_API_KEY=your_rev_ai_api_key
   ```

After setup, the folder structure should be organized as shown below.

```text
LLM-Controlled_Robot/
├── main.py
├── main_prompt.txt
├── teleoperation.py
├── LLM_GUI.py
├── ChatGPT.png
├── resume.mp3
├── req.txt
├── .env
├── Python-SDK/
│   └── mistyPy/
│       └── Robot.py
└── venv/
```

### Notes

#### Model availability

We used `gemini-2.5-flash` to generate Misty's responses and `gpt-4o-mini-tts` to synthesize Misty's speech.

- Since **December 1, 2026**, [Google](https://ai.google.dev/gemini-api/docs/deprecations) has routed requests for `gemini-2.5-flash` to `gemini-3.5-flash-lite`. The original model is no longer available.
- [OpenAI](https://developers.openai.com/api/docs/deprecations/) lists **January 6, 2027** as the shutdown date for `gpt-4o-mini-tts`.

We recommend using supported models and testing Misty’s responses and speech before running the study. Switching models may require changes to the API calls in `main.py`.

#### Rev AI setup

Before running the code, open `venv/lib/python3.13/site-packages/rev_ai/streamingclient.py`. These edits apply to `rev_ai==2.21.0`.

- In `on_connected(job_id)`, replace **line 27** with the following statement.

  ```python
  pass
  ```

- In `_start_send_data_thread`, replace **line 158** with the following condition.

  ```python
  if self.request_thread.is_alive():
  ```

### Running the Study

In each terminal window, open the `LLM-Controlled_Robot` directory and run `source venv/bin/activate`.

1. If your condition uses an interface, **launch it first**.

   | Condition | Interface command | Condition code |
   | --- | --- | --- |
   | Autonomous | No interface required | `0` |
   | Teleoperated | `python teleoperation.py` | `1` |
   | LLM-controlled | `python LLM_GUI.py` | `2` |

2. Start the robot interaction.

   ```bash
   python main.py
   ```

3. Enter the participant code and the condition code when prompted. At the resume prompt, enter `n` for a new interaction or `y` to resume. Resuming plays `resume.mp3` and skips the demonstration. It does not restore the previous conversation.

4. When Misty’s chest light turns green, say “Misty” followed by your question. In the teleoperated condition, use the control panel during the demonstration, then click **Collaboration Ready** to begin the hiring task.

During the hiring task, we used `gemini-2.5-flash` (temperature = 0) with the same prompt to generate Misty's responses across all three conditions.

# Instructions for Running the Code on Windows

For Windows setup instructions, please refer to [Misty Lessons – Desktop Environment](https://lessons.mistyrobotics.com/misty-lessons/desktop-environment).

Then, follow the steps in [Instructions for Running the Code on macOS](#instructions-for-running-the-code-on-macos), adjusting commands and file paths for Windows as needed.