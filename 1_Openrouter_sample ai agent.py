from openai import OpenAI

client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  #api_key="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",
  api_key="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"
)
todos = []

# Tools that the AI can use
def clear_task():
    todos.clear()
    return "Cleared all task"

def add_task(task):
    todos.append(task)
    return f"Added: {task}"

def add_multi_task(task):
    for i in task:
      todos.append(i)
    return

def list_tasks():
    if not todos:
        return "No tasks yet."
    return "\n".join(f"{i+1}. {t}" for i, t in enumerate(todos))

def delete_task(index):
    try:
        removed = todos.pop(index - 1)
        return f"Deleted: {removed}"
    except:
        return "Invalid task number."

while True:
    user = input("tell me : ")
    # First API call with reasoning
    response = client.chat.completions.create(
        # model="x-ai/grok-4.1-fast",
        model="kwaipilot/kat-coder-pro:free",
        messages=[
            {"role": "system",
             "content": f"""
                              You are the task manager agent.  
                              Decide whether the user wants to ADD , ADD_MULTI, LIST , CLEAR, or DELETE a task and provide an casual answer of what you have done 
                              The current task list is:
                              {todos}
                              
                              Respond in JSON as:
                               {{ "action": {{"action": "...", "value": "..."}},
                                  "ai-mind": "..."}}
                                  
                              Important instruction points to note:
                               0. Make sure the output which is the content to be in pure JSON format so that 
                               i can decode without an issue and need not put unneccessary newline or special characters and follow the respond method i saaid below . 
                               1. if the user say that he completed any task then make sure the value is always an interger
                               2. If the user says to remove an item , try to understand which item it relates to and then return the task number
                               3. Do not add any  unneccessary newline or special characters in the output json as it will cause an error while i decode.
                               4. You are allowed to put new line in the value of "ai-mind"
                               5. If the use says more than one task in an input then put then the action should be "ADD_MULTI" and value must be as list like ["task1" ,"task2",..]
                                  but need not mention the task number but only the task.
                               
                           
                          """},
            {"role": "user", "content": user}
        ],
        # extra_body={"reasoning": {"enabled": True}}
    )

    print(response)
    print(response.choices[0].message.content)
    ai = response.choices[0].message.content

    # print("AI plan:", ai)

    import json

    plan = json.loads(ai)
    # print(plan)
    action = plan["action"]["action"]
    value = plan["action"]["value"]
    ai_response = plan["ai-mind"]

    # Execute the action
    if action == "add" or action == "ADD":
        result = add_task(value)
    elif action == "LIST":
        result = list_tasks()
    elif action == "DELETE":
        result = delete_task(int(value))
    elif action == "CLEAR":
        result = clear_task()
    elif action == "ADD_MULTI":
        result = add_multi_task(value)
    else:
        result = "Unknown action."
    # for i in todos:
    #      print(todos[i])
    print(f"""Agent: {ai_response} \n {result} """)
    #print("Agent:", result)

# Extract the assistant message with reasoning_details
# response = response.choices[0].message
#
# print(response)
#
# # Preserve the assistant message with reasoning_details
# messages = [
#   {"role": "user", "content": "How many r's are in the word 'strawberry'?"},
#   {
#     "role": "assistant",
#     "content": response.content,
#     "reasoning_details": response.reasoning_details  # Pass back unmodified
#   },
#   {"role": "user", "content": "Are you sure? Think carefully."}
# ]
#
# # Second API call - model continues reasoning from where it left off
# response2 = client.chat.completions.create(
#   model="x-ai/grok-4.1-fast",
#   messages=messages,
#   extra_body={"reasoning": {"enabled": True}}
# )
#
# print(response2)