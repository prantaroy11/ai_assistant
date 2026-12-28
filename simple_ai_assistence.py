from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
import json
import os

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

MAX_STEPS=5

messages=[]

messages.append(
    {
        "role":"system",
        "content":"You are a helpful assistant And keep your answers short and concise."
    }
)

while True:
    user_input=input("\nMe:")
    if user_input.lower() in ["exit","quit","bye"]:
        break

    messages.append(
        {
            "role":"user",
            "content":user_input
        }
    )
    #chain tool calling
    for step in range(MAX_STEPS):
        response=client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=TOOLS
            )
        
        msg=response.choices[0].message

        if not msg.tool_calls:
            break

        messages.append(msg)

        for tool_call in msg.tool_calls:
            func_name=tool_call.function.name 
            func_arg={}

            try:
                func_arg=json.loads(tool_call.function.arguments)
                fn=FUNCTION_NAME_TO_FUNCTION_MAP.get(func_name)
                result=fn(**func_arg)

            except Exception as e:
                result=f"Error calling function {func_name}: {str(e)}"
            
            messages.append(
                {
                    "role":"tool",
                    "tool_id":tool_call.id,
                    "content":str(result)
                }
            )
    #Run out of steps and the model did not provide a final answer
    else:
        fallback="Sorry, I couldn't provide a final answer within the allowed steps."
        messages.append(
            {
                "role":"assistant",
                "content":fallback
            }
        )
        print("\nAssistant: "+fallback)
        continue
    
    messages.append(
        {
            "role":"assistant",
            "content":msg.content
        }
    )

    print("\nAssistant:",msg.content)