from app.chains import planning_chain

result = planning_chain.invoke({
    "user_request": "How is AI changing software development?"
})

print(result)
print(result.model_dump())