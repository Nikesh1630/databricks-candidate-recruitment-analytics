SELECT
    COUNT(*) AS total_candidates,
    SUM(hired) AS total_hired,
    COUNT_IF(hired = 0) AS not_hired,
    COUNT_IF(hired IS NULL) AS unknown_status,
    ROUND(
        100.0 * SUM(hired) / COUNT(hired), 2
    ) AS hiring_rate_percent,
    MIN(application_date) AS earliest_application,
    MAX(application_date) AS latest_application
FROM workspace.default.gold_candidates;
