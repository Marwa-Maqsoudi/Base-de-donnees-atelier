import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from depots import DepotORM
from modeles import Intervention, Machine


def test_intervention_orm_tout_ou_rien(machines):
    with DepotORM() as depot:
        depot.ajouter_machines(machines)

        identifiant = depot.enregistrer_intervention("M-02", "2026-10-13", "Sara", 45)

        with pytest.raises(IntegrityError):
            depot.enregistrer_intervention("M-02", "2026-10-14", "Sara", 0)

        with Session(depot.moteur) as session:
            machine = session.get(Machine, "M-02")
            assert machine.derniere_revision == "2026-10-13"
            assert session.scalars(select(Intervention.id)).all() == [identifiant]