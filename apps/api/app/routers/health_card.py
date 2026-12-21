from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, Response, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    create_share_token,
    create_signed_download_token,
    get_current_user,
    hash_token,
    record_audit_log,
    verify_signed_download_token,
)
from app.models.entities import (
    Allergy,
    Appointment,
    HealthJournalEntry,
    HealthMeasurement,
    HealthProfile,
    MedicalCondition,
    MedicalDocument,
    Medication,
    RecordSharingPermission,
    User,
    UserProfile,
)
from app.services.storage import delete_private_file, read_private_file, validate_and_save_private_file

router = APIRouter(tags=["Digital Health Card, Vault, Sharing & Journal"])


class HealthProfileUpdate(BaseModel):
    blood_group: Optional[str] = None
    height_cm: Optional[float] = Field(default=None, ge=50, le=250)
    weight_kg: Optional[float] = Field(default=None, ge=15, le=300)
    emergency_contact_name: Optional[str] = None
    emergency_contact_relation: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    relevant_history: Optional[str] = None


class SimpleItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=180)
    secondary: Optional[str] = None
    tertiary: Optional[str] = None


class MeasurementCreate(BaseModel):
    measurement_type: str = Field(min_length=2, max_length=50)
    value_primary: float
    value_secondary: Optional[float] = None
    unit: str = Field(min_length=1, max_length=30)
    notes: Optional[str] = None
    measured_at: Optional[datetime] = None


class ShareCreateRequest(BaseModel):
    recipient_label: str = Field(min_length=2, max_length=180)
    recipient_email: Optional[str] = None
    selected_document_ids: List[str] = Field(default_factory=list)
    include_profile_summary: bool = True
    include_measurements: bool = True
    consent_confirmed: bool = True
    expires_in_hours: int = Field(default=24, ge=1, le=168)


class JournalCreateRequest(BaseModel):
    entry_date: Optional[date] = None
    title: str = Field(min_length=2, max_length=200)
    content: str = Field(min_length=2)
    symptoms: Optional[str] = None
    meals_note: Optional[str] = None
    activity_note: Optional[str] = None
    mood_label: Optional[str] = None
    sleep_hours: Optional[float] = Field(default=None, ge=0, le=24)
    energy_level: Optional[int] = Field(default=None, ge=1, le=5)
    tags: List[str] = Field(default_factory=list)


@router.get("/health-records/card")
def get_health_card(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    hp = db.query(HealthProfile).filter(HealthProfile.user_id == current_user.id).first()
    up = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    allergies = db.query(Allergy).filter(Allergy.user_id == current_user.id).all()
    conditions = db.query(MedicalCondition).filter(MedicalCondition.user_id == current_user.id).all()
    medications = db.query(Medication).filter(Medication.user_id == current_user.id).all()
    measurements = db.query(HealthMeasurement).filter(HealthMeasurement.user_id == current_user.id).order_by(HealthMeasurement.measured_at.desc()).limit(30).all()
    docs = db.query(MedicalDocument).filter(MedicalDocument.user_id == current_user.id).order_by(MedicalDocument.created_at.desc()).all()
    shares = db.query(RecordSharingPermission).filter(RecordSharingPermission.user_id == current_user.id).order_by(RecordSharingPermission.created_at.desc()).all()
    appts = db.query(Appointment).filter(Appointment.user_id == current_user.id).order_by(Appointment.scheduled_at.desc()).limit(10).all()

    timeline = []
    for m in measurements[:10]:
        timeline.append({"kind": "measurement", "date": m.measured_at.isoformat(), "title": f"{m.measurement_type.replace('_', ' ').title()}: {m.value_primary}{f'/{m.value_secondary}' if m.value_secondary else ''} {m.unit}", "meta": "User-entered (not clinically verified)" if not m.verified_clinically else "Clinically verified"})
    for d in docs[:10]:
        timeline.append({"kind": "document", "date": d.created_at.isoformat(), "title": d.title, "meta": d.category})
    for a in appts[:5]:
        timeline.append({"kind": "appointment", "date": a.scheduled_at.isoformat(), "title": a.title, "meta": a.provider_name})
    timeline.sort(key=lambda x: x["date"], reverse=True)

    return {
        "abdm_notice": "Swastha Assist does NOT currently integrate with ABHA/ABDM. All records remain private within your account.",
        "profile": {
            "full_name": current_user.full_name,
            "age_years": up.age_years if up else None,
            "gender": up.gender if up else None,
            "avatar_url": (
                f"/profile/avatar/view?v={int(up.updated_at.timestamp())}"
                if up and up.avatar_storage_key
                else None
            ),
            "blood_group": hp.blood_group if hp else None,
            "height_cm": hp.height_cm if hp else None,
            "weight_kg": hp.weight_kg if hp else None,
            "emergency_contact_name": hp.emergency_contact_name if hp else None,
            "emergency_contact_relation": hp.emergency_contact_relation if hp else None,
            "emergency_contact_phone": hp.emergency_contact_phone if hp else None,
            "relevant_history": hp.relevant_history if hp else None,
        },
        "allergies": [{"id": a.id, "allergen": a.allergen, "severity": a.severity, "notes": a.reaction_notes} for a in allergies],
        "conditions": [{"id": c.id, "condition_name": c.condition_name, "status": c.status, "notes": c.notes} for c in conditions],
        "medications": [{"id": m.id, "name": m.name, "dosage_note": m.dosage_note, "schedule_note": m.schedule_note, "prescribed_by": m.prescribed_by} for m in medications],
        "measurements": [
            {
                "id": m.id, "measurement_type": m.measurement_type, "value_primary": m.value_primary,
                "value_secondary": m.value_secondary, "unit": m.unit, "source": m.source,
                "verified_clinically": m.verified_clinically, "notes": m.notes, "measured_at": m.measured_at.isoformat(),
            }
            for m in measurements
        ],
        "documents": [
            {
                "id": d.id, "title": d.title, "category": d.category, "original_filename": d.original_filename,
                "mime_type": d.mime_type, "file_size_bytes": d.file_size_bytes, "notes": d.notes,
                "document_date": str(d.document_date) if d.document_date else None,
                "created_at": d.created_at.isoformat(),
            }
            for d in docs
        ],
        "shares": [
            {
                "id": s.id, "recipient_label": s.recipient_label, "recipient_email": s.recipient_email,
                "selected_document_ids": s.selected_document_ids_json,
                "include_profile_summary": s.include_profile_summary,
                "include_measurements": s.include_measurements,
                "expires_at": s.expires_at.isoformat(),
                "revoked_at": s.revoked_at.isoformat() if s.revoked_at else None,
            }
            for s in shares
        ],
        "timeline": timeline,
    }


@router.put("/health-records/profile")
def update_health_profile(payload: HealthProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    hp = db.query(HealthProfile).filter(HealthProfile.user_id == current_user.id).first()
    if not hp:
        hp = HealthProfile(user_id=current_user.id)
        db.add(hp)
    for field in ("blood_group", "height_cm", "weight_kg", "emergency_contact_name", "emergency_contact_relation", "emergency_contact_phone", "relevant_history"):
        v = getattr(payload, field)
        if v is not None:
            setattr(hp, field, v)
    db.commit()
    return {"message": "Health profile updated."}


@router.post("/health-records/allergies", status_code=201)
def add_allergy(payload: SimpleItemCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    a = Allergy(user_id=current_user.id, allergen=payload.name.strip(), severity=payload.secondary or "moderate", reaction_notes=payload.tertiary)
    db.add(a)
    db.commit()
    db.refresh(a)
    return {"id": a.id, "allergen": a.allergen}


@router.delete("/health-records/allergies/{item_id}")
def delete_allergy(item_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    a = db.query(Allergy).filter(Allergy.id == item_id, Allergy.user_id == current_user.id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Allergy record not found.")
    db.delete(a)
    db.commit()
    return {"message": "Deleted."}


@router.post("/health-records/conditions", status_code=201)
def add_condition(payload: SimpleItemCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = MedicalCondition(user_id=current_user.id, condition_name=payload.name.strip(), status=payload.secondary or "active", notes=payload.tertiary)
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"id": c.id, "condition_name": c.condition_name}


@router.delete("/health-records/conditions/{item_id}")
def delete_condition(item_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(MedicalCondition).filter(MedicalCondition.id == item_id, MedicalCondition.user_id == current_user.id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Condition not found.")
    db.delete(c)
    db.commit()
    return {"message": "Deleted."}


@router.post("/health-records/medications", status_code=201)
def add_medication(payload: SimpleItemCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = Medication(user_id=current_user.id, name=payload.name.strip(), dosage_note=payload.secondary, schedule_note=payload.tertiary)
    db.add(m)
    db.commit()
    db.refresh(m)
    return {"id": m.id, "name": m.name}


@router.delete("/health-records/medications/{item_id}")
def delete_medication(item_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = db.query(Medication).filter(Medication.id == item_id, Medication.user_id == current_user.id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Medication not found.")
    db.delete(m)
    db.commit()
    return {"message": "Deleted."}


@router.post("/health-records/measurements", status_code=201)
def add_measurement(payload: MeasurementCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = HealthMeasurement(
        user_id=current_user.id,
        measurement_type=payload.measurement_type.strip().lower(),
        value_primary=payload.value_primary,
        value_secondary=payload.value_secondary,
        unit=payload.unit.strip(),
        source="user_entered",
        verified_clinically=False,
        notes=payload.notes,
        measured_at=payload.measured_at or datetime.now(timezone.utc),
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return {"id": m.id, "measurement_type": m.measurement_type, "value_primary": m.value_primary, "unit": m.unit}


@router.delete("/health-records/measurements/{item_id}")
def delete_measurement(item_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = db.query(HealthMeasurement).filter(HealthMeasurement.id == item_id, HealthMeasurement.user_id == current_user.id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Measurement not found.")
    db.delete(m)
    db.commit()
    return {"message": "Deleted."}


# --- Private Medical Document Vault ---

@router.post("/documents/upload", status_code=201)
def upload_medical_document(
    request: Request,
    file: UploadFile = File(...),
    title: str = Form(...),
    category: str = Form("other"),
    notes: str = Form(""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    storage_key, mime_type, size_bytes = validate_and_save_private_file(file)
    doc = MedicalDocument(
        user_id=current_user.id,
        title=title.strip()[:220],
        category=category.strip()[:60],
        original_filename=(file.filename or "document")[:255],
        storage_key=storage_key,
        mime_type=mime_type,
        file_size_bytes=size_bytes,
        notes=notes.strip() or None,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    record_audit_log(
        db, user_id=current_user.id, action="document.upload",
        resource_type="medical_document", resource_id=doc.id,
        ip_address=request.client.host if request.client else None,
        metadata={"category": doc.category, "bytes": doc.file_size_bytes},
    )
    return {"id": doc.id, "title": doc.title, "category": doc.category, "file_size_bytes": doc.file_size_bytes}


@router.get("/documents/{document_id}/signed-url")
def get_signed_document_url(document_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(MedicalDocument).filter(MedicalDocument.id == document_id, MedicalDocument.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    token, expires_at = create_signed_download_token(doc.id, current_user.id)
    return {
        "download_path": f"/api/v1/documents/{doc.id}/download?token={token}&uid={current_user.id}",
        "expires_at": expires_at.isoformat(),
    }


@router.get("/documents/{document_id}/download")
def download_medical_document(
    document_id: str,
    request: Request,
    token: str = Query(...),
    uid: str = Query(...),
    db: Session = Depends(get_db),
):
    if not verify_signed_download_token(document_id, uid, token):
        raise HTTPException(status_code=403, detail="Invalid or expired download link.")
    doc = db.query(MedicalDocument).filter(MedicalDocument.id == document_id, MedicalDocument.user_id == uid).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    raw = read_private_file(doc.storage_key)
    record_audit_log(
        db, user_id=uid, action="document.download",
        resource_type="medical_document", resource_id=doc.id,
        ip_address=request.client.host if request.client else None,
    )
    return Response(
        content=raw,
        media_type=doc.mime_type,
        headers={"Content-Disposition": f'attachment; filename="{doc.original_filename}"'},
    )


@router.delete("/documents/{document_id}")
def delete_medical_document(document_id: str, request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(MedicalDocument).filter(MedicalDocument.id == document_id, MedicalDocument.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    delete_private_file(doc.storage_key)
    db.delete(doc)
    db.commit()
    record_audit_log(
        db, user_id=current_user.id, action="document.delete",
        resource_type="medical_document", resource_id=document_id,
        ip_address=request.client.host if request.client else None,
    )
    return {"message": "Document permanently deleted."}


# --- Consent-Based, Time-Limited, Revocable Record Sharing ---

@router.post("/sharing", status_code=201)
def create_share_link(payload: ShareCreateRequest, request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not payload.consent_confirmed:
        raise HTTPException(status_code=400, detail="Explicit consent is required to share health records.")
    # Verify all selected document IDs belong to the current user
    valid_ids = [
        d.id for d in db.query(MedicalDocument).filter(
            MedicalDocument.user_id == current_user.id,
            MedicalDocument.id.in_(payload.selected_document_ids),
        ).all()
    ] if payload.selected_document_ids else []

    raw_token = create_share_token()
    expires_at = datetime.now(timezone.utc) + timedelta(hours=payload.expires_in_hours)
    perm = RecordSharingPermission(
        user_id=current_user.id,
        recipient_label=payload.recipient_label.strip(),
        recipient_email=payload.recipient_email,
        share_token_hash=hash_token(raw_token),
        selected_document_ids_json=valid_ids,
        include_profile_summary=payload.include_profile_summary,
        include_measurements=payload.include_measurements,
        consent_confirmed=True,
        expires_at=expires_at,
    )
    db.add(perm)
    db.commit()
    db.refresh(perm)
    record_audit_log(
        db, user_id=current_user.id, action="sharing.create",
        resource_type="record_sharing", resource_id=perm.id,
        ip_address=request.client.host if request.client else None,
        metadata={"recipient": perm.recipient_label, "docs_count": len(valid_ids)},
    )
    return {
        "id": perm.id,
        "recipient_label": perm.recipient_label,
        "expires_at": perm.expires_at.isoformat(),
        "share_token_once": raw_token,
        "notice": "Save this time-limited share token now. It is hashed in the database and cannot be displayed again. You may revoke access at any time.",
    }


@router.get("/sharing/access/{raw_token}")
def view_shared_records(raw_token: str, request: Request, db: Session = Depends(get_db)):
    th = hash_token(raw_token)
    perm = db.query(RecordSharingPermission).filter(RecordSharingPermission.share_token_hash == th).first()
    if not perm or perm.revoked_at is not None:
        raise HTTPException(status_code=403, detail="This share link is invalid or has been revoked.")
    exp = perm.expires_at if perm.expires_at.tzinfo else perm.expires_at.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > exp:
        raise HTTPException(status_code=403, detail="This share link has expired.")

    record_audit_log(
        db, user_id=perm.user_id, action="sharing.accessed",
        resource_type="record_sharing", resource_id=perm.id,
        ip_address=request.client.host if request.client else None,
    )
    out: dict = {"recipient_label": perm.recipient_label, "expires_at": perm.expires_at.isoformat()}
    if perm.include_profile_summary:
        hp = db.query(HealthProfile).filter(HealthProfile.user_id == perm.user_id).first()
        out["allergies"] = [a.allergen for a in db.query(Allergy).filter(Allergy.user_id == perm.user_id).all()]
        out["conditions"] = [c.condition_name for c in db.query(MedicalCondition).filter(MedicalCondition.user_id == perm.user_id).all()]
        out["medications"] = [{"name": m.name, "dosage_note": m.dosage_note} for m in db.query(Medication).filter(Medication.user_id == perm.user_id).all()]
        out["blood_group"] = hp.blood_group if hp else None
    if perm.include_measurements:
        out["recent_measurements"] = [
            {"type": m.measurement_type, "value": m.value_primary, "secondary": m.value_secondary, "unit": m.unit, "measured_at": m.measured_at.isoformat()}
            for m in db.query(HealthMeasurement).filter(HealthMeasurement.user_id == perm.user_id).order_by(HealthMeasurement.measured_at.desc()).limit(10).all()
        ]
    out["documents"] = [
        {"title": d.title, "category": d.category, "document_date": str(d.document_date) if d.document_date else None}
        for d in db.query(MedicalDocument).filter(
            MedicalDocument.user_id == perm.user_id,
            MedicalDocument.id.in_(perm.selected_document_ids_json or []),
        ).all()
    ] if perm.selected_document_ids_json else []
    return out


@router.post("/sharing/{share_id}/revoke")
def revoke_share_link(share_id: str, request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    perm = db.query(RecordSharingPermission).filter(
        RecordSharingPermission.id == share_id, RecordSharingPermission.user_id == current_user.id
    ).first()
    if not perm:
        raise HTTPException(status_code=404, detail="Share permission not found.")
    perm.revoked_at = datetime.now(timezone.utc)
    db.commit()
    record_audit_log(
        db, user_id=current_user.id, action="sharing.revoked",
        resource_type="record_sharing", resource_id=perm.id,
        ip_address=request.client.host if request.client else None,
    )
    return {"message": "Access revoked immediately."}


# --- Private Personal Health Journal ---

@router.get("/journal")
def list_journal_entries(search: Optional[str] = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(HealthJournalEntry).filter(HealthJournalEntry.user_id == current_user.id)
    if search:
        term = f"%{search.strip()}%"
        q = q.filter((HealthJournalEntry.title.ilike(term)) | (HealthJournalEntry.content.ilike(term)))
    rows = q.order_by(HealthJournalEntry.entry_date.desc(), HealthJournalEntry.created_at.desc()).all()
    return [
        {
            "id": j.id, "entry_date": str(j.entry_date), "title": j.title, "content": j.content,
            "symptoms": j.symptoms, "meals_note": j.meals_note, "activity_note": j.activity_note,
            "mood_label": j.mood_label, "sleep_hours": j.sleep_hours, "energy_level": j.energy_level,
            "tags": j.tags_json,
        }
        for j in rows
    ]


@router.post("/journal", status_code=201)
def create_journal_entry(payload: JournalCreateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    j = HealthJournalEntry(
        user_id=current_user.id,
        entry_date=payload.entry_date or date.today(),
        title=payload.title.strip(),
        content=payload.content.strip(),
        symptoms=payload.symptoms,
        meals_note=payload.meals_note,
        activity_note=payload.activity_note,
        mood_label=payload.mood_label,
        sleep_hours=payload.sleep_hours,
        energy_level=payload.energy_level,
        tags_json=payload.tags,
    )
    db.add(j)
    db.commit()
    db.refresh(j)
    return {"id": j.id, "entry_date": str(j.entry_date), "title": j.title}


@router.delete("/journal/{entry_id}")
def delete_journal_entry(entry_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    j = db.query(HealthJournalEntry).filter(HealthJournalEntry.id == entry_id, HealthJournalEntry.user_id == current_user.id).first()
    if not j:
        raise HTTPException(status_code=404, detail="Journal entry not found.")
    db.delete(j)
    db.commit()
    return {"message": "Journal entry deleted."}
