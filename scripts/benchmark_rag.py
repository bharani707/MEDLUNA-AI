import json
from medluna.rag import answer, load_encoder, load_generator

def main():
    encoder=load_encoder("models/embedding")
    generator=load_generator("models/generator")
    cases=[
        ("[Page 1]\nPatient age: 42 years.\n[Page 2]\nHemoglobin result: 12 g/dL.", "What is the hemoglobin result?", 2, "12 g/dL"),
        ("[Page 1]\nDocument type: laboratory report.\n[Page 3]\nCollection date: 2026-01-15.", "What is the collection date?", 3, "2026-01-15"),
        ("[Page 1]\nSynthetic report: patient age 42 years.", "What is the capital of France?", None, None)]
    results=[]
    for text,q,page,expected in cases:
        r=answer(text,q,approved=True,encoder=encoder,generator=generator)
        sources=r["sources"]
        results.append({"question":q,"status":r["status"],"answer":r["answer"],
            "top_page":sources[0]["page"] if sources else None,
            "retrieval_correct":bool(sources and sources[0]["page"]==page) if page else not sources,
            "answer_exact":r["answer"]==expected if expected else r["status"]=="insufficient_evidence"})
    print(json.dumps({"cases":results,"retrieval_correct":sum(x["retrieval_correct"] for x in results),"answer_exact":sum(x["answer_exact"] for x in results),"total":len(results)},indent=2))

if __name__=="__main__":
    main()
