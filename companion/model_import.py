"""Read-only libSBML projection for the local model session."""

from __future__ import annotations

import hashlib
import math
import re
from urllib.parse import urlsplit

from companion.contract import element_identity

MAX_MODEL_BYTES = 4 * 1024 * 1024


class ModelImportError(ValueError):
    """Input cannot be safely represented by the Phase 4A importer."""


def project_sbml(source: bytes) -> dict:
    if not source or len(source) > MAX_MODEL_BYTES:
        raise ModelImportError("Choose a nonempty SBML file no larger than 4 MiB.")
    try:
        text = source.decode("utf-8-sig")
    except UnicodeError as exc:
        raise ModelImportError("Only UTF-8 SBML files are supported.") from exc
    encoding = re.match(r"""^<\?xml\s+[^?]*\bencoding\s*=\s*['"]([^'"]+)""", text)
    if encoding and encoding[1].lower() != "utf-8":
        raise ModelImportError("Only UTF-8 SBML files are supported.")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", text, re.IGNORECASE):
        raise ModelImportError("SBML files with XML document types or entity declarations are unsupported.")

    try:
        import libsbml as sbml
    except ImportError as exc:
        raise ModelImportError("libSBML is unavailable in this Python environment.") from exc

    document = sbml.readSBMLFromString(text)
    model = document.getModel()
    if not model:
        raise ModelImportError("Could not read an SBML model. Choose an SBML XML file.")
    if document.getLevel() != 3 or document.getVersion() not in (1, 2):
        raise ModelImportError("Only SBML Level 3 Core Version 1 or 2 is supported.")
    core = f"http://www.sbml.org/sbml/level3/version{document.getVersion()}/core"
    namespaces = document.getNamespaces()
    if any(
        namespaces.getURI(i).startswith("http://www.sbml.org/sbml/level3/")
        and namespaces.getURI(i) != core
        for i in range(namespaces.getLength())
    ):
        raise ModelImportError("SBML Level 3 extension packages are unsupported by this importer.")
    reject_errors(sbml, document)
    document.checkConsistency()
    reject_errors(sbml, document)

    revision = hashlib.sha256(source).hexdigest()
    model_id = model.getId() or f"sbml-{revision[:12]}"
    warnings = []
    elements = []
    assigned = {entry.getSymbol() for entry in model.getListOfInitialAssignments()}
    for kind, entries in (
        ("compartment", model.getListOfCompartments()),
        ("species", model.getListOfSpecies()),
        ("reaction", model.getListOfReactions()),
    ):
        for entry in entries:
            sid = entry.getId()
            if not sid:
                raise ModelImportError(f"Every {kind} needs an SBML SId for a stable view.")
            projected = {
                "identity": element_identity(model_id, revision, kind, sid),
                "existing_annotations": annotations_for(sbml, entry, warnings),
            }
            if entry.isSetName():
                projected["display_name"] = entry.getName()
            if kind == "species":
                projected["compartment_id"] = entry.getCompartment()
            if kind == "reaction":
                projected["reversible"] = entry.getReversible()
                if entry.isSetCompartment():
                    projected["compartment_id"] = entry.getCompartment()
                projected["participants"] = {
                    "reactants": [participant(ref, assigned) for ref in entry.getListOfReactants()],
                    "products": [participant(ref, assigned) for ref in entry.getListOfProducts()],
                    "modifiers": [{"sid": ref.getSpecies()} for ref in entry.getListOfModifiers()],
                }
            elements.append(projected)
    return {
        "model_id": model_id,
        "model_revision": revision,
        "source_model_id": model.getId() or None,
        "display_name": model.getName() or model_id,
        "elements": elements,
        "review_decisions": [],
        "import_notices": list(dict.fromkeys(warnings)),
    }


def reject_errors(sbml, document):
    for index in range(document.getNumErrors()):
        error = document.getError(index)
        if error.getSeverity() >= sbml.LIBSBML_SEV_ERROR:
            # libSBML's full diagnostic can include fragments of the input.
            raise ModelImportError(
                f"Invalid or unsupported SBML (line {error.getLine()}, libSBML error {error.getErrorId()})."
            )


def participant(reference, assigned):
    value = reference.getStoichiometry()
    if (not reference.getConstant() or reference.getId() in assigned
            or not math.isfinite(value)):
        raise ModelImportError("Dynamic or unspecified stoichiometry cannot be displayed safely.")
    return {"sid": reference.getSpecies(), "stoichiometry": value}


def annotations_for(sbml, entry, warnings):
    rows = []
    for index in range(entry.getNumCVTerms()):
        cv = entry.getCVTerm(index)
        biological = cv.getQualifierType() == sbml.BIOLOGICAL_QUALIFIER
        qualifier = (sbml.BiolQualifierType_toString(cv.getBiologicalQualifierType())
                     if biological else sbml.ModelQualifierType_toString(cv.getModelQualifierType()))
        if cv.getNumNestedCVTerms():
            warnings.append("Nested CVTerms are preserved in the source and omitted from the view.")
        for resource in range(cv.getNumResources()):
            uri = cv.getResourceURI(resource)
            record = {"term": uri, "resource_uri": uri, "origin": "model", "scope": "whole_entity"}
            if qualifier:
                record["qualifier"] = qualifier
                record["qualifier_kind"] = "biological" if biological else "model"
            try:
                parsed = urlsplit(uri)
            except ValueError:
                parsed = None
            if parsed and parsed.hostname == "identifiers.org":
                parts = re.split(r"[:/]", parsed.path.strip("/"), maxsplit=1)
                if len(parts) == 2 and all(parts):
                    record.update(namespace=parts[0], accession=parts[1], term=":".join(parts))
            rows.append(record)
    if entry.isSetAnnotation() and not rows:
        warnings.append("Annotation XML outside supported CVTerms is preserved in the source.")
    return rows
