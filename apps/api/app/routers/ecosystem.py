from __future__ import annotations

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.service import get_ai_status
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.entities import (
    Appointment,
    Article,
    AuditLog,
    CaregiverPermission,
    CommunityComment,
    CommunityPost,
    CommunityReport,
    FamilyProfile,
    FoodItem,
    ProfessionalProfile,
    Recipe,
    User,
    WorkoutProgram,
    YogaCourse,
)

router = APIRouter(tags=["Community, Family, Professionals, Admin & System"])
settings = get_settings()


class PostCreate(BaseModel):
    category: str = "general"
    title: str = Field(min_length=4, max_length=220)
    body: str = Field(min_length=8, max_length=4000)


class CommentCreate(BaseModel):
    body: str = Field(min_length=2, max_length=1500)


class ReportCreate(BaseModel):
    reason: str = Field(min_length=3, max_length=100)
    details: Optional[str] = None


class FamilyCreate(BaseModel):
    member_name: str = Field(min_length=2, max_length=160)
    relationship_label: str = Field(min_length=2, max_length=60)
    member_email: Optional[str] = None
    is_dependent: bool = False
    age_group: str = "adult"


class AppointmentCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    provider_name: str = Field(min_length=2, max_length=180)
    scheduled_at: datetime
    notes: Optional[str] = None


class AdminArticleCreate(BaseModel):
    slug: str = Field(min_length=3, max_length=140)
    title: str = Field(min_length=4, max_length=220)
    category: str
    audience: str = "all"
    summary: str
    body_markdown: str
    reading_minutes: int = 4


# --- System & Honest Integration Status ---

@router.get("/system/health")
def system_health():
    return {"status": "ok", "service": settings.APP_NAME, "environment": settings.APP_ENV}


@router.get("/system/integrations")
def integration_status():
    return {
        "database": "sqlite_local" if settings.is_sqlite else "postgresql",
        "supabase_auth_storage": settings.supabase_configured,
        "google_oauth": settings.google_oauth_configured,
        "smtp_email": settings.smtp_configured,
        "telemedicine_enabled": False,
        "abdm_abha_integrated": False,
        "ai": get_ai_status(),
    }


# --- Community (Moderated, separate from private health records) ---

@router.get("/community/posts")
def list_posts(category: Optional[str] = None, search: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(CommunityPost).filter(CommunityPost.moderation_status == "published")
    if category:
        q = q.filter(CommunityPost.category == category)
    if search:
        term = f"%{search.strip()}%"
        q = q.filter((CommunityPost.title.ilike(term)) | (CommunityPost.body.ilike(term)))
    posts = q.order_by(CommunityPost.created_at.desc()).limit(50).all()
    return [
        {
            "id": p.id,
            "author_display_name": p.author_display_name,
            "category": p.category,
            "title": p.title,
            "body": p.body,
            "created_at": p.created_at.isoformat(),
            "comments": [
                {"id": c.id, "author_display_name": c.author_display_name, "body": c.body, "created_at": c.created_at.isoformat()}
                for c in p.comments if c.moderation_status == "published"
            ],
        }
        for p in posts
    ]


@router.post("/community/posts", status_code=201)
def create_post(payload: PostCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    display = current_user.full_name.split()[0] + (" (Demo)" if current_user.is_demo else "")
    p = CommunityPost(
        user_id=current_user.id,
        author_display_name=display,
        category=payload.category,
        title=payload.title.strip(),
        body=payload.body.strip(),
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return {"id": p.id, "title": p.title, "category": p.category}


@router.post("/community/posts/{post_id}/comments", status_code=201)
def add_comment(post_id: str, payload: CommentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Discussion not found.")
    display = current_user.full_name.split()[0] + (" (Demo)" if current_user.is_demo else "")
    c = CommunityComment(post_id=p.id, user_id=current_user.id, author_display_name=display, body=payload.body.strip())
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"id": c.id, "body": c.body, "author_display_name": c.author_display_name}


@router.post("/community/posts/{post_id}/report", status_code=201)
def report_post(post_id: str, payload: ReportCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Discussion not found.")
    r = CommunityReport(reporter_user_id=current_user.id, post_id=p.id, reason=payload.reason, details=payload.details)
    db.add(r)
    db.commit()
    return {"message": "Report submitted to moderators for review."}


# --- Professionals & Appointments (No invented doctors!) ---

@router.get("/professionals")
def list_verified_professionals(db: Session = Depends(get_db)):
    profs = db.query(ProfessionalProfile).filter(ProfessionalProfile.verification_status == "verified").all()
    return {
        "telemedicine_enabled": False,
        "notice": (
            "Telemedicine, video consultations, and clinical payments remain disabled until "
            "healthcare professionals complete credential verification and regulatory compliance review."
        ),
        "professionals": [
            {
                "id": p.id, "display_name": p.display_name, "specialization": p.specialization,
                "availability_notes": p.availability_notes, "telemedicine_enabled": p.telemedicine_enabled,
            }
            for p in profs
        ],
    }


@router.get("/appointments")
def list_appointments(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    appts = db.query(Appointment).filter(Appointment.user_id == current_user.id).order_by(Appointment.scheduled_at.desc()).all()
    return [
        {
            "id": a.id, "title": a.title, "provider_name": a.provider_name,
            "scheduled_at": a.scheduled_at.isoformat(), "status": a.status, "notes": a.notes,
        }
        for a in appts
    ]


@router.post("/appointments", status_code=201)
def add_self_tracked_appointment(payload: AppointmentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    a = Appointment(
        user_id=current_user.id, title=payload.title.strip(), provider_name=payload.provider_name.strip(),
        scheduled_at=payload.scheduled_at, status="self_tracked", notes=payload.notes,
    )
    db.add(a)
    db.commit()
    db.refresh(a)
    return {"id": a.id, "title": a.title, "status": a.status}


# --- Family & Caregiver Management ---

@router.get("/family")
def list_family_members(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    members = db.query(FamilyProfile).filter(FamilyProfile.user_id == current_user.id).all()
    return {
        "privacy_note": "Adult family members retain full control over their private health records and mental wellness journals.",
        "members": [
            {
                "id": m.id, "member_name": m.member_name, "relationship_label": m.relationship_label,
                "member_email": m.member_email, "is_dependent": m.is_dependent,
                "age_group": m.age_group, "status": m.status,
                "permissions": [
                    {"id": p.id, "scope": p.scope, "is_granted": p.is_granted}
                    for p in db.query(CaregiverPermission).filter(CaregiverPermission.family_profile_id == m.id).all()
                ],
            }
            for m in members
        ],
    }


@router.post("/family", status_code=201)
def invite_family_member(payload: FamilyCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = FamilyProfile(
        user_id=current_user.id,
        member_name=payload.member_name.strip(),
        relationship_label=payload.relationship_label.strip(),
        member_email=payload.member_email,
        is_dependent=payload.is_dependent,
        age_group=payload.age_group,
        status="active" if payload.is_dependent else "invited_pending",
    )
    db.add(m)
    db.flush()
    for scope in ("appointments", "emergency_info"):
        db.add(CaregiverPermission(family_profile_id=m.id, owner_user_id=current_user.id, scope=scope, is_granted=False))
    db.commit()
    db.refresh(m)
    return {"id": m.id, "member_name": m.member_name, "status": m.status}


@router.delete("/family/{member_id}")
def revoke_family_member(member_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = db.query(FamilyProfile).filter(FamilyProfile.id == member_id, FamilyProfile.user_id == current_user.id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Family profile not found.")
    db.delete(m)
    db.commit()
    return {"message": "Family access removed."}


# --- Least-Privilege Administration Portal ---
# NOTE: Admins do NOT receive access to private health cards, journals, or mood logs.

@router.get("/admin/overview")
def admin_overview(
    admin_user: User = Depends(require_roles("admin", "moderator", "content_editor")),
    db: Session = Depends(get_db),
):
    reports = db.query(CommunityReport).filter(CommunityReport.status == "open").all()
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(25).all()
    return {
        "privacy_boundary": "Least-privilege RBAC active: administrators manage platform catalog, moderation, and audit metadata — private patient health records are inaccessible via admin endpoints.",
        "counts": {
            "total_accounts": db.query(User).count(),
            "articles": db.query(Article).count(),
            "foods": db.query(FoodItem).count(),
            "recipes": db.query(Recipe).count(),
            "workout_programs": db.query(WorkoutProgram).count(),
            "yoga_courses": db.query(YogaCourse).count(),
            "open_reports": len(reports),
        },
        "reports": [
            {"id": r.id, "post_id": r.post_id, "reason": r.reason, "details": r.details, "status": r.status}
            for r in reports
        ],
        "audit_logs": [
            {"id": l.id, "action": l.action, "resource_type": l.resource_type, "created_at": l.created_at.isoformat()}
            for l in logs
        ],
        "integrations": integration_status(),
    }


@router.post("/admin/articles", status_code=201)
def admin_create_article(
    payload: AdminArticleCreate,
    admin_user: User = Depends(require_roles("admin", "content_editor")),
    db: Session = Depends(get_db),
):
    if db.query(Article).filter(Article.slug == payload.slug).first():
        raise HTTPException(status_code=409, detail="Article slug already exists.")
    art = Article(
        slug=payload.slug.strip(), title=payload.title.strip(), category=payload.category,
        audience=payload.audience, summary=payload.summary.strip(),
        body_markdown=payload.body_markdown.strip(), reading_minutes=payload.reading_minutes,
        review_status="awaiting_clinical_review",
    )
    db.add(art)
    db.commit()
    db.refresh(art)
    return {"id": art.id, "slug": art.slug, "title": art.title}


@router.post("/admin/reports/{report_id}/resolve")
def resolve_report(
    report_id: str,
    hide_post: bool = False,
    admin_user: User = Depends(require_roles("admin", "moderator")),
    db: Session = Depends(get_db),
):
    r = db.query(CommunityReport).filter(CommunityReport.id == report_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Report not found.")
    r.status = "resolved"
    if hide_post and r.post_id:
        p = db.query(CommunityPost).filter(CommunityPost.id == r.post_id).first()
        if p:
            p.moderation_status = "hidden_by_moderator"
    db.commit()
    return {"message": "Report resolved."}
