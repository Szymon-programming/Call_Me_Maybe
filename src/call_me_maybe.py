from pathlib import Path
from src.parser import (parse_arguments, functions_definitions_reader,
                        prompts_reader, output_writer, FileException,
                        OutputChecker)
from src.model_loader import load_model, ModelException
from src.model_dictionary import build_vocabulary
from src.constraints_automaton import build_plans_dict
from src.generation import (build_toolbox, ModelSession,
                            generate_answer)
from src.prompt_result_builder import (build_prompt,
                                       build_result)
import sys


def main() -> int:
    """Run the program: load the input files and write the results.

    The function reads command-line arguments, loads
    and validates the functions definitions and the prompts,
    and saves the result to the output file.

    Returns:
        Exit code: 0 on success, 1 if input output
        or any unexpected error.
    """
    paths = parse_arguments()
    try:
        functions_defs = functions_definitions_reader(
            paths.functions_definition)
        prompts = prompts_reader(paths.input)
        print(f"Loaded {len(functions_defs.root)} functions "
              f"and {len(prompts.root)} prompts")
        plans = build_plans_dict(functions_defs.root)
        model = load_model()
        model_vocab_path = model.get_path_to_vocab_file()
        model_vocabulary = build_vocabulary(Path(model_vocab_path))
        toolbox = build_toolbox(plans, model_vocabulary.text_to_id,
                                model_vocabulary.id_to_text)
        results_list: list[OutputChecker] = []
        for item in prompts.root:
            session = ModelSession(model=model)
            text = build_prompt(functions_defs.root, item.prompt)
            session.add_forced(text)
            answer = generate_answer(session, toolbox)
            print(answer)
            results_list.append(build_result(item.prompt, answer, plans))
        print(f"loaded: {len(model_vocabulary.text_to_id)} text tokens")
        output_writer(paths.output, results_list)
        print(f"Saved {len(results_list)} elements "
              f"to {paths.output}")
    except FileException as e:
        print(e, file=sys.stderr)
        return 1
    except ModelException as e:
        print(e, file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1
    return 0
