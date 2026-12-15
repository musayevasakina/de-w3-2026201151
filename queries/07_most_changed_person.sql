SET search_path TO de_w3, public;
SELECT person_id, COUNT(*) AS version_count,
       STRING_AGG(
           CONCAT(valid_from, ' to ', valid_to, ' | branch=', b.branch_name, ' | plan=', plan),
           E'\n' ORDER BY valid_from
       ) AS all_versions
FROM dim_person p
JOIN dim_branch b ON b.branch_sk = p.branch_sk
GROUP BY person_id
ORDER BY version_count DESC, person_id
LIMIT 1;
