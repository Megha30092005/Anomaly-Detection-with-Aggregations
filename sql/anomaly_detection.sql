/*
SQL-Based Anomaly Detection Query

This query:
1. Aggregates daily values by metric
2. Creates rolling baseline using previous days
3. Creates weekday seasonal baseline
4. Calculates z-score
5. Flags anomalies using statistical and business thresholds

SQLite does not have a built-in STDDEV function, so standard deviation is calculated as:

sqrt(avg(x*x) - avg(x) * avg(x))
*/

WITH daily_metrics AS (
    SELECT
        event_date,
        metric_name,
        SUM(metric_value) AS metric_value
    FROM business_events
    GROUP BY event_date, metric_name
),

rolling_baseline AS (
    SELECT
        event_date,
        metric_name,
        metric_value,

        AVG(metric_value) OVER (
            PARTITION BY metric_name
            ORDER BY event_date
            ROWS BETWEEN 28 PRECEDING AND 1 PRECEDING
        ) AS rolling_avg,

        AVG(metric_value * metric_value) OVER (
            PARTITION BY metric_name
            ORDER BY event_date
            ROWS BETWEEN 28 PRECEDING AND 1 PRECEDING
        ) AS rolling_avg_square,

        CAST(strftime('%w', event_date) AS INTEGER) AS weekday
    FROM daily_metrics
),

seasonal_baseline AS (
    SELECT
        current.event_date,
        current.metric_name,
        current.metric_value,
        current.rolling_avg,
        current.rolling_avg_square,
        AVG(history.metric_value) AS weekday_avg
    FROM rolling_baseline current
    LEFT JOIN daily_metrics history
        ON current.metric_name = history.metric_name
        AND CAST(strftime('%w', current.event_date) AS INTEGER) = CAST(strftime('%w', history.event_date) AS INTEGER)
        AND history.event_date < current.event_date
        AND history.event_date >= date(current.event_date, '-84 days')
    GROUP BY
        current.event_date,
        current.metric_name,
        current.metric_value,
        current.rolling_avg,
        current.rolling_avg_square
),

scored AS (
    SELECT
        event_date,
        metric_name,
        metric_value,
        ROUND(COALESCE(weekday_avg, rolling_avg), 2) AS expected_value,

        ROUND(
            CASE
                WHEN rolling_avg_square IS NULL OR rolling_avg IS NULL THEN NULL
                WHEN rolling_avg_square - (rolling_avg * rolling_avg) < 0 THEN 0
                ELSE sqrt(rolling_avg_square - (rolling_avg * rolling_avg))
            END,
            2
        ) AS std_dev,

        ROUND(
            CASE
                WHEN rolling_avg_square IS NULL OR rolling_avg IS NULL THEN NULL
                WHEN sqrt(rolling_avg_square - (rolling_avg * rolling_avg)) = 0 THEN NULL
                ELSE (metric_value - COALESCE(weekday_avg, rolling_avg)) / sqrt(rolling_avg_square - (rolling_avg * rolling_avg))
            END,
            2
        ) AS z_score,

        ROUND(
            CASE
                WHEN COALESCE(weekday_avg, rolling_avg) = 0 THEN NULL
                ELSE ((metric_value - COALESCE(weekday_avg, rolling_avg)) * 100.0) / COALESCE(weekday_avg, rolling_avg)
            END,
            2
        ) AS pct_change
    FROM seasonal_baseline
)

SELECT
    event_date,
    metric_name,
    metric_value,
    expected_value,
    std_dev,
    z_score,
    pct_change,
    CASE
        WHEN metric_name = 'chargebacks' THEN 5
        WHEN metric_name = 'refunds' THEN 4
        WHEN metric_name = 'signups' THEN 3
        ELSE 1
    END AS business_weight,

    ROUND(
        ABS(COALESCE(z_score, 0)) *
        ABS(COALESCE(pct_change, 0)) *
        CASE
            WHEN metric_name = 'chargebacks' THEN 5
            WHEN metric_name = 'refunds' THEN 4
            WHEN metric_name = 'signups' THEN 3
            ELSE 1
        END,
        2
    ) AS severity_score
FROM scored
WHERE
    z_score IS NOT NULL
ORDER BY event_date DESC, severity_score DESC;
