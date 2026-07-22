from abc import ABC, abstractmethod
import m2cgen as m2c

class BaseTargetExporter(ABC):
    """Abstract base exporter interface for target code generation."""

    @property
    @abstractmethod
    def target_name(self) -> str:
        """Name of the target (e.g. 'java', 'c', 'python')."""
        pass

    @property
    @abstractmethod
    def artifact_extension(self) -> str:
        """File extension for generated artifact."""
        pass

    @property
    @abstractmethod
    def mime_type(self) -> str:
        """MIME type for generated artifact (e.g. 'text/x-java-source')."""
        pass

    @property
    def kind(self) -> str:
        """Kind category of artifact (default: 'generated-source')."""
        return "generated-source"

    def format_filename(self, model_name: str) -> str:
        """Pushes filename formatting convention to target exporter."""
        if self.target_name == "java":
            return f"{model_name}.{self.artifact_extension}"
        return f"{model_name.lower()}.{self.artifact_extension}"

    @abstractmethod
    def generate_code(self, model: any, model_name: str) -> str:
        """Generates source code string for given model."""
        pass

def unwrap_model(model: any):
    from mml.pipeline_compiler import is_pipeline, extract_pipeline_steps
    if is_pipeline(model):
        _, estimator = extract_pipeline_steps(model)
        return estimator
    return model

class JavaExporter(BaseTargetExporter):
    target_name = "java"
    artifact_extension = "java"
    mime_type = "text/x-java-source"

    def generate_code(self, model: any, model_name: str) -> str:
        from mml.pipeline_compiler import is_pipeline, extract_pipeline_steps, generate_java_preprocessor
        from mml.ast_utils import transform_java_pipeline_ast
        actual_model = unwrap_model(model)
        java_code = m2c.export_to_java(actual_model, package_name="com.mml.generated", class_name=model_name)
        if is_pipeline(model):
            transformers, estimator = extract_pipeline_steps(model)
            n_features = getattr(estimator, "n_features_in_", 10)
            java_preproc = generate_java_preprocessor(transformers, n_features)
            return transform_java_pipeline_ast(java_code, java_preproc)
        return java_code

class CExporter(BaseTargetExporter):
    target_name = "c"
    artifact_extension = "c"
    mime_type = "text/x-csrc"

    def generate_code(self, model: any, model_name: str) -> str:
        from mml.pipeline_compiler import is_pipeline, extract_pipeline_steps, generate_c_preprocessor
        from mml.ast_utils import validate_c_ast
        
        actual_model = unwrap_model(model)
        c_model_code = m2c.export_to_c(actual_model, function_name=f"score_{model_name.lower()}")
        if is_pipeline(model):
            transformers, estimator = extract_pipeline_steps(model)
            n_features = getattr(estimator, "n_features_in_", 10)
            preproc_code = generate_c_preprocessor(transformers, n_features)
            wrapper_func = f"""
static inline double score_{model_name.lower()}_pipeline(const double* input) {{
    double processed[{n_features}];
    preprocess_features(input, processed);
    return score_{model_name.lower()}(processed);
}}
"""
            final_code = f"{preproc_code}\n\n{c_model_code}\n{wrapper_func}"
        else:
            final_code = c_model_code

        validate_c_ast(final_code)
        return final_code

class PythonExporter(BaseTargetExporter):
    target_name = "python"
    artifact_extension = "py"
    mime_type = "text/x-python"

    def generate_code(self, model: any, model_name: str) -> str:
        from mml.pipeline_compiler import is_pipeline, extract_pipeline_steps, generate_python_preprocessor
        from mml.ast_utils import transform_python_pipeline_ast
        actual_model = unwrap_model(model)
        if is_pipeline(model):
            transformers, estimator = extract_pipeline_steps(model)
            n_features = getattr(estimator, "n_features_in_", 10)
            py_preproc = generate_python_preprocessor(transformers, n_features)
            py_code = m2c.export_to_python(actual_model, function_name="score_estimator")
            return transform_python_pipeline_ast(py_preproc, py_code)
        return m2c.export_to_python(actual_model, function_name="score")

class SwiftExporter(BaseTargetExporter):
    target_name = "swift"
    artifact_extension = "swift"
    mime_type = "text/x-swift"

    def format_filename(self, model_name: str) -> str:
        return f"{model_name}.swift"

    def generate_code(self, model: any, model_name: str) -> str:
        from mml.pipeline_compiler import is_pipeline, extract_pipeline_steps, generate_c_preprocessor
        actual_model = unwrap_model(model)
        c_code = m2c.export_to_c(actual_model, function_name=f"score_{model_name.lower()}")
        
        preproc_c = ""
        swift_preprocess_call = ""
        if is_pipeline(model):
            transformers, estimator = extract_pipeline_steps(model)
            n_features = getattr(estimator, "n_features_in_", 10)
            preproc_c = generate_c_preprocessor(transformers, n_features)
            swift_preprocess_call = """
        var processed = [Double](repeating: 0.0, count: input.count)
        preprocess_features(&inputC, &processed)
        inputC = processed"""

        swift_wrapper = f"""// Generated by MML CLI (Zero-Dependency Swift Model)
import Foundation

{preproc_c}

{c_code}

public class {model_name} {{
    public static func score(_ input: [Double]) -> [Double] {{
        var inputC = input{swift_preprocess_call}
        let result = score_{model_name.lower()}(&inputC)
        return [result]
    }}
}}
"""
        return swift_wrapper



# Registry of supported target exporters
EXPORTER_REGISTRY = {
    JavaExporter.target_name: JavaExporter(),
    SwiftExporter.target_name: SwiftExporter(),
    CExporter.target_name: CExporter(),
    PythonExporter.target_name: PythonExporter(),
}

def get_exporter(target: str) -> BaseTargetExporter:
    target_clean = target.lower().strip()
    if target_clean not in EXPORTER_REGISTRY:
        raise ValueError(f"Unsupported export target '{target}'. Supported targets are: {list(EXPORTER_REGISTRY.keys())}")
    return EXPORTER_REGISTRY[target_clean]

