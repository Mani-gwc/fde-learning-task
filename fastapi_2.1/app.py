from fastapi import FastAPI,HTTPException,Response,status,Request
from pydantic import BaseModel
app=FastAPI();
customer=[
    {
        "customer_id": 101,
        "name": "Mani",
        "email": "mani@gmail.com",
        "age": 22,
        "city": "Hosur"
    },
    {
        "customer_id": 102,
        "name": "Arun",
        "email": "arun@gmail.com",
        "age": 25,
        "city": "Chennai"
    },
    {
        "customer_id": 103,
        "name": "Priya",
        "email": "priya@gmail.com",
        "age": 27,
        "city": "Bengaluru"
    },
    {
        "customer_id": 104,
        "name": "Kumar",
        "email": "kumar@gmail.com",
        "age": 24,
        "city": "Coimbatore"
    },
    {
        "customer_id": 105,
        "name": "Divya",
        "email": "divya@gmail.com",
        "age": 28,
        "city": "Chennai"
    },
    {
        "customer_id": 120,
        "name": "Sanjay",
        "email": "sanjay@gmail.com",
        "age": 26,
        "city": "Salem"
    },
    {
        "customer_id": 121,
        "name": "Nandhini",
        "email": "nandhini@gmail.com",
        "age": 1,
        "city": "Chennai"
    },
    {
        "customer_id": 122,
        "name": "Senthil",
        "email": "senthil@gmail.com",
        "age": 120,
        "city": "Madurai"
    },
    {
        "customer_id": 127,
        "name": "Joseph",
        "email": "joseph@gmail.com",
        "age": 30,
        "city": "Trichy"
    }]
class Customer(BaseModel):
    name: str
    email: str
    age: int
    city:str
    id:int | None =None
@app.get('/health')
def health():
    return {"status":200,"message":"Backend is running sucessfully"}

@app.get('/customer')
async def list_customer(limit:int=10):
    
    return customer

@app.post('/customer')
async def create_customer(c:Customer,response:Response,request:Request):
    print(request.method)
    data=c.model_dump()
    data['customer_id']=130
    customer.append(data);
    response.status_code=status.HTTP_201_CREATED
    return {"message":"Customer created sucessfully"}

@app.get('/customer/{id}')
async def getcustomer(id:int):
    for i in customer:
        if i["customer_id"]==id:
            return i
    raise HTTPException(status_code=404,detail='Customer not found')