import hashlib
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.database import SessionLocal, init_db
from app.models import Proposal, User
from app.auth import hash_password
from app.ai.embeddings import generate_proposal_embeddings
from app.routers.auth_router import router as auth_router
from app.routers.proposals_router import router as proposals_router
from app.routers.analysis_router import router as analysis_router

SEED_PROPOSALS = [
    {
        "title": "CampusBot: An AI Chatbot for College Queries",
        "problem_statement": "Students struggle to find timely answers about academic calendars, exam schedules, hostel rules, and fee deadlines scattered across notice boards.",
        "proposed_solution": "Build a conversational AI chatbot trained on official college announcements and FAQs so students can ask natural-language questions 24/7.",
        "core_features": ["Natural language Q&A", "Academic calendar lookup", "Hostel & mess FAQ", "Multi-turn chat interface"],
        "technology_stack": ["Python", "FastAPI", "React", "PostgreSQL", "OpenAI API"],
        "target_users": "Undergraduate and postgraduate college students and admission applicants.",
        "implementation_approach": "RAG pipeline indexing college circulars with vector embeddings and FastAPI chat endpoint.",
    },
    {
        "title": "RuleMate: A Chatbot That Answers Questions About College Rules",
        "problem_statement": "Freshmen and students frequently violate attendance, library, and disciplinary regulations because the 150-page student handbook is difficult to navigate.",
        "proposed_solution": "Create an interactive rule-lookup chatbot that parses the institute rulebook and provides instant clause citations for student queries.",
        "core_features": ["Rulebook semantic search", "Attendance policy calculator", "Disciplinary clause citation", "Chat interface"],
        "technology_stack": ["Python", "FastAPI", "TypeScript", "React", "pgvector"],
        "target_users": "College students, wardens, and academic advisors.",
        "implementation_approach": "Chunking institute ordinance PDFs into vector embeddings with cosine similarity retrieval.",
    },
    {
        "title": "DocuAssist: A Student Assistant That Searches College Documents",
        "problem_statement": "Important university circulars, syllabus PDFs, and scholarship forms are buried across multiple department portals, wasting student time.",
        "proposed_solution": "An AI-powered student assistant that indexes all university documents and retrieves exact paragraphs and download links from natural language queries.",
        "core_features": ["Document ingestion pipeline", "Semantic paragraph retrieval", "Syllabus & circular search", "Source link preview"],
        "technology_stack": ["Python", "FastAPI", "SentenceTransformers", "PostgreSQL", "React"],
        "target_users": "University students and faculty members.",
        "implementation_approach": "PDF text extraction with SentenceTransformer embeddings and PostgreSQL vector search.",
    },
    {
        "title": "UniPDF QA: An AI System That Answers Questions Using University PDFs",
        "problem_statement": "Students waste hours reading lengthy university PDF handbooks and exam notifications to find specific eligibility or grading criteria.",
        "proposed_solution": "Develop an automated PDF question-answering system where students ask questions and receive grounded answers extracted from official university PDFs.",
        "core_features": ["PDF upload & parsing", "Grounded Q&A generation", "Page number citations", "Follow-up query support"],
        "technology_stack": ["Python", "FastAPI", "PyPDF", "Gemini API", "React"],
        "target_users": "College students and exam cell coordinators.",
        "implementation_approach": "Extract text from university PDFs, embed chunks in vector store, and synthesize answers via LLM.",
    },
    {
        "title": "SmartDesk: A Campus Helpdesk Chatbot",
        "problem_statement": "The college admin helpdesk is overwhelmed with repetitive student emails and long queues regarding bonafide certificates, transcripts, and hostel rules.",
        "proposed_solution": "Deploy an automated 24/7 campus helpdesk chatbot that resolves routine student queries instantly and escalates complex tickets to staff.",
        "core_features": ["24/7 automated query resolution", "FAQ knowledge base search", "Ticket escalation workflow", "Student portal widget"],
        "technology_stack": ["Python", "FastAPI", "React", "PostgreSQL", "Tailwind CSS"],
        "target_users": "College students, administrative helpdesk staff, and campus management.",
        "implementation_approach": "Embedding-based semantic FAQ matcher paired with an LLM response generator.",
    },
]


def seed_initial_data():
    if settings.ENVIRONMENT.lower() in {"production", "prod"}:
        return
    db = SessionLocal()
    try:
        demo_user = db.query(User).filter(User.email == settings.DEMO_USER_EMAIL.lower()).first()
        if not demo_user:
            demo_user = User(
                email=settings.DEMO_USER_EMAIL.lower(),
                full_name="Amaan Demo Team",
                password_hash=hash_password(settings.DEMO_USER_PASSWORD),
                role=settings.DEMO_USER_ROLE if settings.DEMO_USER_ROLE in {"student", "mentor", "judge", "admin"} else "student",
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)

        if db.query(Proposal).count() == 0:
            for item in SEED_PROPOSALS:
                emb = generate_proposal_embeddings(item)
                c_hash = hashlib.sha256(item["title"].encode("utf-8")).hexdigest()
                db.add(
                    Proposal(
                        owner_id=demo_user.id,
                        title=item["title"],
                        problem_statement=item["problem_statement"],
                        proposed_solution=item["proposed_solution"],
                        core_features=item["core_features"],
                        technology_stack=item["technology_stack"],
                        target_users=item["target_users"],
                        implementation_approach=item["implementation_approach"],
                        combined_embedding=emb["combined_embedding"],
                        problem_embedding=emb["problem_embedding"],
                        solution_embedding=emb["solution_embedding"],
                        content_hash=c_hash,
                    )
                )
            db.commit()
    except Exception as exc:
        print(f"[SEED INFO] Seed skipped or deferred: {exc}")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.require_secure_production_secrets()
    init_db()
    seed_initial_data()
    yield


app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > settings.MAX_REQUEST_BYTES:
                return JSONResponse(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    content={"detail": "Request body too large."},
                )
        except ValueError:
            return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"detail": "Invalid Content-Length."})
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    return response


@app.get("/api/v1/health")
def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}


app.include_router(auth_router)
app.include_router(proposals_router)
app.include_router(analysis_router)
