"""Apply research grants to existing roles using an explicitly supplied admin connection."""
import argparse
import os

from sqlalchemy import create_engine

from farm_twin.db.research_permissions import grant_research_roles


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema", required=True)
    parser.add_argument("--prediction-role", required=True)
    parser.add_argument("--evaluation-role", required=True)
    args = parser.parse_args()
    url = os.environ.get("FARM_TWIN_ROLE_ADMIN_DB_URL")
    if not url:
        parser.error("FARM_TWIN_ROLE_ADMIN_DB_URL is required")
    engine = create_engine(url)
    try:
        with engine.begin() as conn:
            grant_research_roles(conn, schema=args.schema, prediction_role=args.prediction_role,
                                 evaluation_role=args.evaluation_role)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
