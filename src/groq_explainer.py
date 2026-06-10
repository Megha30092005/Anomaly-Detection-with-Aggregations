import os
from typing import Optional
from dotenv import load_dotenv
import pandas as pd

load_dotenv()


def explain_anomalies_with_groq(anomalies: pd.DataFrame) -> str:
    """Use Groq AI to explain anomalies in business-friendly language."""
    if anomalies.empty:
        return "No anomalies matched the current alert threshold."

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    if not api_key or api_key == "your_groq_api_key_here":
        return (
            "Groq API key is not configured. Add GROQ_API_KEY to your .env file.\n\n"
            + create_local_explanation(anomalies)
        )

    try:
        from groq import Groq

        client = Groq(api_key=api_key)

        sample = anomalies.head(20).to_dict(orient="records")

        prompt = f"""
You are a business analytics assistant.

Explain these anomaly detection results clearly for a business team.

Rules:
- Do not overstate certainty.
- Mention that thresholds are business decisions.
- Prioritize the most important alerts.
- Explain whether each anomaly is a spike or drop.
- Keep the response practical.

Anomaly records:
{sample}
"""

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You explain SQL anomaly detection results in clear business language.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

        return response.choices[0].message.content

    except Exception as exc:
        return (
            f"Groq explanation failed: {exc}\n\n"
            + create_local_explanation(anomalies)
        )


def create_local_explanation(anomalies: pd.DataFrame) -> str:
    """Fallback explanation without Groq."""
    top = anomalies.sort_values("severity_score", ascending=False).head(5)

    lines = [
        "Local Business Explanation",
        "",
        "The system found anomalies based on z-score, percentage change, and business severity.",
        "These alerts should be reviewed as business signals, not automatic proof of a problem.",
        "",
        "Top alerts:",
    ]

    for _, row in top.iterrows():
        lines.append(
            f"- {row['event_date']}: {row['metric_name']} showed a {row['direction']} "
            f"with value {row['metric_value']}, expected around {row['expected_value']}, "
            f"z-score {row['z_score']}, and {row['pct_change']}% change."
        )

    lines.append("")
    lines.append(
        "Recommendation: Review only the highest-severity alerts first to avoid alert fatigue."
    )

    return "\n".join(lines)
