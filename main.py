from fastapi import FastAPI,HTTPException
import psycopg2
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

connection = psycopg2.connect(os.getenv('DATABASE_URL'))

cursor=connection.cursor()
# cursor.execute('INSERT INTO students VALUES (%s,%s, %s)', (104,'DEV', 'Computer Science'))
# connection.commit()

class Student(BaseModel):
    id : int = None
    name : str = None
    course : str = None


#GET ALL STUDENTS
@app.get('/students')
def get_students():
    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()
    # return rows

    result = []
    for num in rows:
        result.append({
            'id':num[0],
            'name':num[1],
            'course':num[2]
        })
    return result

@app.get('/students/{id}')
def get_student(id:int):
    try:
        cursor.execute("SELECT * FROM students WHERE id = %s", (id,))
        row = cursor.fetchone()
        return {
            'id': row[0],
            'name': row[1],
            'course': row[2]
            }
    except Exception as e:
        raise HTTPException(status_code=404, detail='Student not found')
        

#POST A NEW STUDENT
@app.post('/students')
def create_student_record(student:Student):

    try:
        cursor.execute('INSERT INTO students VALUES (%s,%s,%s)',(student.id, student.name, student.course))
        connection.commit()
        return {
            'message': 'Student record created successfully!'
        }
    except psycopg2.IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=404, detail='Student record already exists')





@app.put('/students/{id}')
def replace_student_record(id:int, student:Student):
    try:
        cursor.execute('UPDATE students SET id = %s, name = %s, course = %s WHERE id =%s',(student.id, student.name, student.course, id))
        connection.commit()
        
        if(cursor.rowcount==0):
            raise HTTPException(status_code=404, detail='Student record not found')
        else:
            return {
                'message': 'Student record updated successfully!'
            }
    except Exception as e:
        raise HTTPException(status_code=404, detail='New Student Already Exists')





@app.patch('/students/{id}')
def update_record(id:int, student:Student):
    if(student.id!=None):
        cursor.execute('UPDATE students SET id=%s WHERE id=%s', (student.id,id))
        connection.commit()
        
    if(student.name!=None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s', (student.name,id))
        connection.commit()

    if(student.course!=None):
        cursor.execute('UPDATE students SET course=%s WHERE id=%s', (student.course,id))
        connection.commit()
    return {
    'message': 'Student record updated successfully!'}



@app.delete('/students/{id}')
def delete_record(id:int):
    cursor.execute('DELETE FROM students WHERE id=%s',(id,))
    connection.commit()
    if(cursor.rowcount==0):
        raise HTTPException(status_code=404, detail='Student record not found')
    else:
        return{
            'message': 'Student record deleted successfully!'
        }
