# Contributing

1. Request private repository access from the maintainers. Check the course collaboration policy before sharing work. Discuss the intended change in an issue, without including review text.
2. Create a branch, e.g. `git switch -c fix/negation`. Keep language changes in `preprocess.py` so training and prediction stay consistent.
3. Add a small original fixture in `tests/`. Run the unit tests and smoke procedure in the README. For modeling changes report the split, seed, counts, parameters and hardware; use a training-only validation split to make decisions.
4. Open a pull request with the motivation, commands, observed results, limitations and any AI assistance. Include a regression check and explain any changes to the input contract.
5. Review the staged diff for tokens, personal data, notebook paths, private logs, CSV inputs and model artifacts. Submit only material you have permission to license under MIT. Dataset terms remain separate.

Maintainers should verify train/test isolation, compare like-for-like metrics, and reproduce the demonstration before merging. To report a privacy issue, contact the repository owner privately and avoid repeating the sensitive material.
