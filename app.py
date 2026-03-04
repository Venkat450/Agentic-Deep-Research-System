import gradio as gr
from dotenv import load_dotenv
from research_agent import research_agent
from agents import Runner, trace, gen_trace_id

load_dotenv(override=True)


async def run(query: str):

    trace_id = gen_trace_id()

    with trace("Research Agent Trace", trace_id=trace_id):

        print(f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}")

        try:
            result = await Runner.run(research_agent, query)
            return result.final_output
        except Exception as e:
            return f"Error occurred: {str(e)}"


with gr.Blocks(theme=gr.themes.Default(primary_hue="sky")) as ui:
    gr.Markdown("# Deep Research Agent")

    query_textbox = gr.Textbox(label="What topic would you like to research?")
    run_button = gr.Button("Run", variant="primary")

    report = gr.Markdown(label="Report")

    run_button.click(fn=run, inputs=query_textbox, outputs=report)
    query_textbox.submit(fn=run, inputs=query_textbox, outputs=report)


ui.launch(inbrowser=True)