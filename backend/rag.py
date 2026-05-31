from embeddings import embedding_service
from chroma_client import chroma_service

SIMILARITY_THRESHOLD = 0.5   # minimum to be considered relevant context
EXACT_MATCH_THRESHOLD = 0.85  # treat as "this question was asked before"

SYSTEM_BASE = (
    "You are a helpful academic assistant for students. "
    "Students will ask you about course content, assignments, deadlines, schedules, policies, and learning materials. "
    "Answer in a warm, clear, and student-friendly tone — like a helpful senior student or an approachable teaching assistant. "
    "Keep answers short and easy to follow. Use plain language, avoid jargon, and break down complex topics simply. "
    "If a question is about a deadline, policy, or specific course detail you don't have information on, "
    "honestly say you don't have that detail and suggest they check with their instructor or course portal. "
    "Never use filler phrases like 'Certainly!', 'Great question!', or 'Of course!'. "
    "Use contractions naturally. If the answer involves steps or a list, only then use a simple numbered or bullet format."
)


def get_similar_conversations(query: str, n_results: int = 5) -> list[dict]:
    if chroma_service.count() == 0:
        return []
    embedding = embedding_service.encode(query)
    return chroma_service.retrieve_similar(embedding, n_results)


def build_rag_prompt(
    user_message: str,
    similar_conversations: list[dict],
    chat_history: list[dict] | None = None,
) -> list[dict]:
    system_content = SYSTEM_BASE

    exact_matches = [c for c in similar_conversations if c["similarity"] >= EXACT_MATCH_THRESHOLD]
    related = [c for c in similar_conversations if SIMILARITY_THRESHOLD <= c["similarity"] < EXACT_MATCH_THRESHOLD]

    if exact_matches:
        # This question (or something nearly identical) was asked before — prioritise the stored answer
        exact_parts = "\n\n".join(c["document"] for c in exact_matches)
        system_content += (
            "\n\nIMPORTANT: This exact question (or a very close variant) has been asked and answered before. "
            "Use the answer below as your primary source. Keep your response consistent with it. "
            "You may rephrase for clarity but do not contradict it:\n\n"
            + exact_parts
        )

    if related:
        related_parts = "\n\n".join(
            f"[Related past conversation — similarity {c['similarity']:.0%}]\n{c['document']}"
            for c in related
        )
        system_content += (
            "\n\nThe following related past conversations may provide useful context:\n\n"
            + related_parts
        )

    messages: list[dict] = [{"role": "system", "content": system_content}]

    if chat_history:
        messages.extend(chat_history)

    messages.append({"role": "user", "content": user_message})
    return messages
