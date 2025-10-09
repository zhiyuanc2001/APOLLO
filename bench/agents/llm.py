from openai import OpenAI

api_client = OpenAI(api_key="your api key", base_url="")

local_client = OpenAI(api_key="EMPTY", base_url="http://localhost:8000/v1")


def completion_api(
    messages,
    model,
    tools,
    temperature,
    max_tokens
):

    completion_res = api_client.chat.completions.create(
        messages=messages,
        model=model,
        tools=tools,
        temperature=temperature,
        max_tokens=max_tokens,
    )
        
    return completion_res


def completion_local(
    messages,
    model,
    tools,
    temperature,
    max_tokens
):
    if "-think" in model:
        enable_thinking = True
    else:
        enable_thinking = False
    
    completion_res = local_client.chat.completions.create(
        model=model,
        messages=messages,
        tools=tools,
        temperature=temperature,
        max_tokens=max_tokens,
        extra_body={
            "repetition_penalty": 1.05,
            "chat_template_kwargs": {"enable_thinking": enable_thinking}  # default to True
        },
    )

    return completion_res
    
    
def completion_func(
    messages,
    model,
    tools=None,
    temperature=0.0,
    max_tokens=512
):
    if "gpt" in model or "gemini" in model:
        return completion_api(messages, model, tools, temperature, max_tokens)
    else:
        return completion_local(messages, model, tools, temperature, max_tokens)