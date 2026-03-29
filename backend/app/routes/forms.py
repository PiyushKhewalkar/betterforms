from h11._abnf import status_code
from urllib.request import HTTPRedirectHandler
from fastapi import APIRouter, Depends, HTTPException
from app.model.forms import Form, FormCreate, Question, QuestionCreate
from app.database.mongo import db
from uuid import uuid4
from app.routes.auth import get_current_user
from app.model.user import User

form_router = APIRouter(prefix="/forms", tags=["forms"])

@form_router.post("/create")
async def create_form(req: FormCreate, current_user: User = Depends(get_current_user)):
    # Create the full Form object with internal fields
    form_dict = req.dict()
    form_dict["id"] = str(uuid4())
    form_dict["owner_id"] = current_user.id
    
    # Store in DB
    db.forms.insert_one(form_dict)

    return {
        "message": "Form created successfully",
        "id": form_dict["id"]
    }

@form_router.get("/", response_model=list[Form])
async def get_all_forms(current_user: User = Depends(get_current_user)):
    forms_cursor = db.forms.find({"owner_id": current_user.id})
    
    forms = []
    for form in forms_cursor:
        if "_id" in form:
            del form["_id"]
        # Ensure it matches the Form model
        forms.append(Form(**form))
    
    return forms

@form_router.get("/{form_id}", response_model=Form)
async def get_form(form_id: str, current_user: User = Depends(get_current_user)):
    form = db.forms.find_one({"id": form_id, "owner_id": current_user.id})
    
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
        
    if "_id" in form:
        del form["_id"]
        
    return Form(**form)

@form_router.post("/{form_id}/questions", response_model=Question)
async def add_question(form_id: str, question_req: QuestionCreate, current_user: User = Depends(get_current_user)):
    # First, verify that the form exists and belongs to the current user
    form = db.forms.find_one({"id": form_id, "owner_id": current_user.id})

    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    # Create the full Question object
    question_dict = question_req.dict()
    question_dict["id"] = str(uuid4())
    question_dict["form_id"] = form_id
    
    # Store in DB (questions collection)
    db.questions.insert_one(question_dict)

    if "_id" in question_dict:
        del question_dict["_id"]

    return Question(**question_dict)

@form_router.get("/{form_id}/questions", response_model=list[Question])
async def get_questions(form_id: str, current_user: User = Depends(get_current_user)):
    # Verify form ownership
    form = db.forms.find_one({"id": form_id, "owner_id": current_user.id})
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
        
    questions_cursor = db.questions.find({"form_id": form_id})
    questions = []
    for q in questions_cursor:
        if "_id" in q:
            del q["_id"]
        questions.append(Question(**q))
    
    return questions

@form_router.put("/{form_id}/questions/{question_id}", response_model=Question)
async def update_question(form_id: str, question_id: str, question_req: QuestionCreate, current_user: User = Depends(get_current_user)):
    form = db.forms.find_one({"id": form_id, "owner_id": current_user.id})
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
        
    question_dict = question_req.dict()
    # Preserve the existing ID and form_id
    question_dict["id"] = question_id
    question_dict["form_id"] = form_id
    
    result = db.questions.update_one(
        {"id": question_id, "form_id": form_id},
        {"$set": question_dict}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Question not found")
        
    return Question(**question_dict)