from ..models.models import Business, User

def get_business_or_404(db: Session, business_id: int, user_id: str) -> Business:
    """
    Fetch a business by ID, strictly enforcing ownership by user_id (Clerk Auth ID).
    Raises 404 if business doesn't exist or doesn't belong to the user.
    """
    business = (
        db.query(Business)
        .join(User)
        .filter(
            Business.id == business_id,
            User.auth_id == user_id
        )
        .first()
    )

    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    return business
