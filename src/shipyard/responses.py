"""Optional Responses API boundary. No operational state or future inputs here."""
from __future__ import annotations

import asyncio
import hashlib
import importlib.metadata
import time
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, ValidationError, model_validator

from .case_files import case_input_files
from .contracts import DTO, canonical, digest, parse_json
from .reports import (ClarifyReply, LookupReply, ProposalReply, REPLY, RULE_REPLY, ReportInput, RuleProposalReply,
                      HISTORY_INSTRUCTIONS, RULE_INSTRUCTIONS, ModelCallFailure, SYSTEM_INSTRUCTION,
                      MAX_RESPONSE_BYTES, MAX_MODEL_CALLS, MAX_CALL_CAP, REVIEW_INSTRUCTION, ROLE_REPLY,
                      SPLIT_ROLES, InterpretReply, VerifyReply, RuleVerifyReply, role_instructions)
from .llm_budget import BudgetLedger, BudgetExceeded
from .openai_settings import read_openai_settings

SDK_VERSION = "3.46.0"
API_BASE = "https://api.openai.com/v1"
WIRE_VERSION = "responses-v1"


class LLMPolicy(DTO):
    schema_version: Literal["1.0"] = "1.0"
    model: Literal["gpt-6-luna"] = "gpt-6-luna"
    project_id: str | None = None
    approved_for_paid_calls: bool = False
    data_policy: Literal["SYNTHETIC_DEV_ONLY"] = "SYNTHETIC_DEV_ONLY"
    max_input_tokens: Annotated[int, Field(ge=1, le=12000)] = 12000
    max_output_tokens: Annotated[int, Field(ge=64, le=1000)] = 1000
    request_timeout_seconds: Annotated[int, Field(ge=1, le=15)] = 15
    report_deadline_seconds: Annotated[int, Field(ge=1, le=45)] = 45
    run_deadline_seconds: Annotated[int, Field(ge=1, le=180)] = 180
    max_reports_per_run: Annotated[int, Field(ge=1)] = 3
    report_budget_micro_usd: Annotated[int, Field(ge=1)] = 5000
    run_budget_micro_usd: Annotated[int, Field(ge=1)] = 50000
    project_budget_micro_usd: Annotated[int, Field(ge=1)] = 100000
    input_sha256: dict[str, str] = Field(default_factory=dict)
    # Approves sending earlier runs' synthetic report outcomes as similar examples.
    history_retrieval_approved: bool = False
    rule_knowledge_sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")] | None = None
    # Generation calls (and ledger request slots) per report: 2 = lookup + propose, 3 = X01 arms.
    max_model_calls_per_report: Annotated[int, Field(ge=MAX_MODEL_CALLS, le=MAX_CALL_CAP)] = MAX_MODEL_CALLS

    @model_validator(mode="after")
    def report_budget_covers_every_call(self):
        if self.max_model_calls_per_report * generation_cost_micro_usd(
                self.max_input_tokens, self.max_output_tokens) > self.report_budget_micro_usd:
            raise ValueError("report budget cannot reserve max_model_calls_per_report full-size calls")
        return self


def load_policy(path: Path, *, dotenv_path: Path | None = None) -> LLMPolicy:
    policy = LLMPolicy.model_validate(parse_json(path.read_text(encoding="utf-8")))
    if dotenv_path is not None and not (policy.project_id or "").strip():
        project_id = read_openai_settings(dotenv_path)["OPENAI_PROJECT_ID"]
        if project_id:
            policy.project_id = project_id
    return policy


def validate_live_inputs(root: Path, policy: LLMPolicy, case: str):
    inputs = case_input_files(case, include_reports=True)
    if set(policy.input_sha256) != set(inputs):
        raise ValueError("DATA_POLICY_REJECTED: the approved input paths do not match this case")
    for name in inputs:
        if hashlib.sha256((root/name).read_bytes()).hexdigest() != policy.input_sha256[name]:
            raise ValueError(f"DATA_POLICY_REJECTED: approved input hash changed: {name}")


def generation_cost_micro_usd(input_tokens: int, output_tokens: int) -> int:
    # Standard Luna, no cache writes, text only; round upward to a micro-dollar.
    return (input_tokens + 5 * output_tokens + 9) // 10


def function_tools(after_lookup: bool = False, *, with_rules: bool = False, role: str | None = None) -> list[dict]:
    def strict(node):
        if isinstance(node, dict):
            node.pop("default", None)
            node.pop("title", None)
            if "properties" in node:
                node["required"] = list(node["properties"])
                node["additionalProperties"] = False
            for value in node.values():
                strict(value)
        elif isinstance(node, list):
            for value in node:
                strict(value)
    proposal = RuleProposalReply if with_rules else ProposalReply
    models = {None: [("lookup_evidence", LookupReply), ("propose", proposal), ("clarify", ClarifyReply)],
              "interpret": [("interpret", InterpretReply), ("clarify", ClarifyReply)],
              "verify": [("verify", RuleVerifyReply if with_rules else VerifyReply)],
              "coordinate": [("propose", proposal), ("clarify", ClarifyReply)]}[role]
    result = []
    for name, model in models:
        if after_lookup and name == "lookup_evidence":
            continue
        schema = model.model_json_schema()
        strict(schema)
        result.append({"type":"function", "name":name, "strict":True, "parameters":schema,
                       "description":{"lookup_evidence":"Read current evidence for the reported target.",
                       "propose":"Propose an event for deterministic validation; never execute it.",
                       "clarify":"Request clarification when identity or interpretation is uncertain.",
                       "interpret":"State the reported target, lookup observation kind, candidate event and unresolved items.",
                       "verify":"Judge whether the looked-up evidence supports the candidate event."}[name]})
    return result


def credential_status(policy: LLMPolicy, *, dotenv_path: Path | None = None) -> dict:
    return {"api_key_present":bool(read_openai_settings(dotenv_path)["OPENAI_API_KEY"]),
            "project_configured":bool(policy.project_id and policy.project_id.strip()),
            "model":policy.model, "paid_calls_approved":policy.approved_for_paid_calls,
            "data_policy":policy.data_policy, "model_access":"NOT_CHECKED",
            "responses_permission":"NOT_CHECKED", "billing_quota":"NOT_CHECKED"}


def preflight(policy: LLMPolicy, *, check_access: bool = False, dotenv_path: Path | None = None) -> dict:
    result = credential_status(policy, dotenv_path=dotenv_path)
    try:
        result["sdk_version"] = importlib.metadata.version("openai")
    except importlib.metadata.PackageNotFoundError:
        result["sdk_version"] = None
    result["generation_requests"] = 0
    result["generation_limits"] = policy.model_dump(exclude={"input_sha256","project_id"})
    if check_access:
        if not result["api_key_present"] or not result["project_configured"] or not result["sdk_version"]:
            result["model_access"] = "CREDENTIALS_OR_SDK_MISSING"
        else:
            async def check():
                client = sdk_client(policy, dotenv_path=dotenv_path)
                try:
                    return await check_model_access(policy,client)
                finally:
                    await client.close()
            result.update(asyncio.run(check()))
    return result


def sdk_client(policy: LLMPolicy, *, dotenv_path: Path | None = None):
    from openai import AsyncOpenAI
    import httpx2
    key = read_openai_settings(dotenv_path)["OPENAI_API_KEY"]
    if not key or not policy.project_id or not policy.project_id.strip():
        raise ValueError("LLM_CREDENTIALS_MISSING: set the API key and project ID in .env or the environment")
    # Explicit host and disabled environment proxies avoid accidental credential routing.
    return AsyncOpenAI(api_key=key,project=policy.project_id,base_url=API_BASE,
        max_retries=0,timeout=policy.request_timeout_seconds,
        http_client=httpx2.AsyncClient(trust_env=False,follow_redirects=False))


def classify_error(error: Exception) -> tuple[str, str]:
    name = type(error).__name__
    code = getattr(error,"status_code",None)
    if isinstance(error,TimeoutError) or name == "APITimeoutError":
        return "MODEL_TIMEOUT", "API_OR_LOCAL_DEADLINE"
    if code == 401: return "MODEL_AUTH_ERROR", "API_AUTHENTICATION_FAILED"
    if code == 403: return "MODEL_PERMISSION_ERROR", "API_PERMISSION_DENIED"
    if code == 404: return "MODEL_NOT_FOUND", "MODEL_OR_ENDPOINT_UNAVAILABLE"
    if code == 429:
        body = getattr(error,"body",{})
        detail = body.get("error",body) if isinstance(body,dict) else {}
        if isinstance(detail,dict) and detail.get("code") in {"insufficient_quota","billing_hard_limit_reached",
            "project_spend_limit_exceeded","organization_spend_limit_exceeded",
            "organization_usage_limit_exceeded","credit_balance_exhausted"}:
            return "MODEL_QUOTA_ERROR", "API_QUOTA_EXHAUSTED"
        return "MODEL_RATE_LIMIT", "API_RATE_LIMITED"
    if name == "APIConnectionError": return "MODEL_CONNECTION_ERROR", "API_CONNECTION_FAILED"
    if code and code >= 500: return "MODEL_SERVICE_ERROR", "API_SERVICE_FAILURE"
    if code: return "MODEL_REQUEST_ERROR", "API_REQUEST_REJECTED"
    return "MODEL_ERROR", "PROVIDER_PROTOCOL_ERROR"


async def check_model_access(policy: LLMPolicy, client) -> dict:
    """Read-only metadata check, not a generation or a billing approval."""
    try:
        async with asyncio.timeout(policy.request_timeout_seconds):
            result = await client.models.retrieve(policy.model)
        return {"model_access":"METADATA_VISIBLE", "model":result.id,
                "responses_permission":"NOT_PROVEN", "billing_quota":"NOT_PROVEN"}
    except Exception as error:
        status, reason = classify_error(error)
        return {"model_access":status,"reason_code":reason,
                "responses_permission":"NOT_PROVEN","billing_quota":"NOT_PROVEN"}


class ResponsesReportModel:
    def __init__(self, policy: LLMPolicy, ledger: BudgetLedger, *, allow_paid: bool = False,
                 client_factory=None, clock=time.monotonic, dotenv_path: Path | None = None):
        self.policy = policy.model_copy(deep=True)
        if not allow_paid or not policy.approved_for_paid_calls:
            raise ValueError("PAID_CALLS_NOT_APPROVED")
        if not policy.project_id or not policy.project_id.strip():
            raise ValueError("LLM_PROJECT_REQUIRED")
        if policy.project_id != ledger.project_id:
            raise ValueError("LLM_LEDGER_PROJECT_MISMATCH")
        self.ledger, self.clock = ledger, clock
        self._client_factory = client_factory or (lambda: sdk_client(self.policy, dotenv_path=dotenv_path))
        self._client = None
        self._runner = asyncio.Runner()
        self._started = clock()
        self._reports = {}
        self._run_id = None
        self._halted = False
        self.last_call_metadata = {}
        # Count requests sit outside the generation ledger; kept so their possible fee is visible.
        self.token_count = {"requests": 0, "counted_input_tokens": 0}

    def _fail(self, status, reason):
        raise ModelCallFailure(status,reason,dict(self.last_call_metadata))

    def _checked(self, value, model) -> dict:
        """Only a schema-valid earlier output crosses to the provider; nothing else rides along."""
        try:
            return model.model_validate(value).model_dump(mode="json")
        except ValidationError:
            self._fail("INVALID_MODEL_REQUEST","MISSING_ROLE_INPUT")

    def respond(self, request: dict) -> str:
        self.last_call_metadata = {"provider":"openai", "wire_version":WIRE_VERSION,
                                   "requested_model":self.policy.model, "sdk_version":SDK_VERSION}
        if self._halted:
            self._fail("MODEL_SESSION_STOPPED","PREVIOUS_PROVIDER_FAILURE")
        report = ReportInput.model_validate(request["report"])
        similar_reports = request.get("similar_reports")
        if similar_reports is not None and not self.policy.history_retrieval_approved:
            self._fail("INVALID_MODEL_REQUEST", "HISTORY_RETRIEVAL_NOT_APPROVED")
        with_rules = request.get("use_kr_rules") is True
        lookup = request.get("lookup_result")
        if (with_rules and self.policy.rule_knowledge_sha256 is None
                or not with_rules and lookup and "rule_excerpts" in lookup):
            self._fail("INVALID_MODEL_REQUEST", "RULE_KNOWLEDGE_NOT_APPROVED")
        context = {key: request[key] for key in ("known_ids", "allowed_event_kinds", "state_version", "now_tick")}
        if similar_reports is not None:
            context["similar_reports"] = similar_reports
        if with_rules:
            context["use_kr_rules"] = True
        context_hash = digest(context)
        if self._run_id is not None and self._run_id != report.run_id:
            self._fail("INVALID_MODEL_REQUEST","MODEL_INSTANCE_RUN_MISMATCH")
        self._run_id = report.run_id
        role = request.get("role")
        state = self._reports.get(report.report_id)
        if state is None:
            if request.get("lookup_result") is not None or len(self._reports) >= self.policy.max_reports_per_run:
                self._fail("MODEL_CALL_LIMIT","REPORT_SESSION_LIMIT")
            state = {"started":self.clock(), "calls":0, "history":None, "split":role is not None,
                     "report_hash":digest(report),"context_hash":context_hash, "with_rules":with_rules}
            self._reports[report.report_id] = state
        if state["report_hash"] != digest(report) or state["context_hash"] != context_hash:
            self._fail("INVALID_MODEL_REQUEST","REPORT_CONTEXT_CHANGED")
        if state["calls"] >= self.policy.max_model_calls_per_report:
            self._fail("MODEL_CALL_LIMIT","GENERATION_CALL_LIMIT")
        state["must_cite"] = bool(lookup and lookup.get("rule_excerpts"))
        public = {"report":{"text":report.text,"target_hint":report.target_hint.model_dump() if report.target_hint else None},
                  "known_ids":request["known_ids"],"allowed_event_kinds":request["allowed_event_kinds"],"now_tick":request["now_tick"]}
        if similar_reports is not None:
            public["similar_reports"] = similar_reports
        if state["split"]:
            # Each role is a single-shot request: fixed role text, its own tools, and only the
            # structured outputs of earlier roles, never their conversation.
            if role != SPLIT_ROLES[state["calls"]]:
                self._fail("INVALID_MODEL_REQUEST","ROLE_ORDER")
            if role == "verify":
                if lookup is None:
                    self._fail("INVALID_MODEL_REQUEST","MISSING_TOOL_RESULT")
                public = {"interpretation":self._checked(request.get("interpretation"), InterpretReply),
                          "lookup_result":lookup}
            elif role == "coordinate":
                public = {"interpretation":self._checked(request.get("interpretation"), InterpretReply),
                          "verification":self._checked(request.get("verification"),
                                                       RuleVerifyReply if with_rules else VerifyReply),
                          "known_ids":request["known_ids"],"allowed_event_kinds":request["allowed_event_kinds"]}
                if with_rules:
                    # Excerpts only: evidence and the report text still stop at the earlier roles.
                    public["rule_excerpts"] = (lookup or {}).get("rule_excerpts", [])
            inputs = [{"role":"user","content":canonical(public)}]
            instructions = role_instructions(role, with_rules=with_rules, with_history=similar_reports is not None)
            tools = function_tools(with_rules=with_rules, role=role)
            state["schema"] = ROLE_REPLY[role][with_rules]
        else:
            if role is not None:
                self._fail("INVALID_MODEL_REQUEST","ROLE_ORDER")
            after_first = state["calls"] > 0
            if not after_first:
                inputs = [{"role":"user","content":canonical(public)}]
            else:
                # The previous call's function output: lookup evidence, or the proposal to self-review.
                pending = state.get("pending", "lookup_evidence") if state["history"] else None
                if pending == "lookup_evidence" and lookup is not None:
                    output = lookup
                elif pending == "propose" and request.get("review") is not None:
                    output = {"proposal":self._checked(request["review"].get("proposal"),
                                                       RuleProposalReply if with_rules else ProposalReply)}
                else:
                    self._fail("INVALID_MODEL_REQUEST","MISSING_TOOL_RESULT")
                inputs = [*state["history"], {"type":"function_call_output", "call_id":state["call_id"],
                                             "output":canonical(output)}]
            instructions = SYSTEM_INSTRUCTION + HISTORY_INSTRUCTIONS if similar_reports is not None else SYSTEM_INSTRUCTION
            if with_rules:
                instructions += RULE_INSTRUCTIONS
            if after_first and pending == "propose":
                instructions += REVIEW_INSTRUCTION
            tools = function_tools(after_first, with_rules=with_rules)
            state["schema"] = RULE_REPLY if with_rules else REPLY
        payload = {"model":self.policy.model, "instructions":instructions,
                   "input":inputs,"tools":tools, "tool_choice":"required",
                   "parallel_tool_calls":False,"reasoning":{"effort":"none"},"truncation":"disabled"}
        state["calls"] += 1
        self.last_call_metadata["generation_attempt"] = state["calls"]
        try:
            return self._runner.run(self._respond(report,state,payload))
        except ModelCallFailure:
            raise
        except Exception as error:
            self._halted = True
            status,reason = classify_error(error)
            self._fail(status,reason)

    async def _respond(self, report, state, payload):
        def remaining_time():
            remaining = min(self.policy.report_deadline_seconds-(self.clock()-state["started"]),
                            self.policy.run_deadline_seconds-(self.clock()-self._started))
            if remaining <= 0:
                self._fail("MODEL_TIMEOUT","REPORT_OR_RUN_DEADLINE")
            return remaining
        remaining_time()
        amount = generation_cost_micro_usd(self.policy.max_input_tokens,self.policy.max_output_tokens)
        try:
            reservation = self.ledger.reserve(report.run_id,report.report_id,amount,
                                             max_requests_per_report=self.policy.max_model_calls_per_report)
        except BudgetExceeded as error:
            self._halted = True
            self._fail("MODEL_CALL_LIMIT" if error.code=="REPORT_REQUEST_LIMIT_EXCEEDED" else "MODEL_BUDGET_EXCEEDED",error.code)
        self.last_call_metadata.update(reservation_id=reservation,reserved_micro_usd=amount,
                                       usage_status="UNKNOWN_RESERVATION_RETAINED",network_stage="TOKEN_COUNT")
        async with asyncio.timeout(remaining_time()):
            if self._client is None:
                self._client = self._client_factory()
            remaining_time()
            self.token_count["requests"] += 1
            async with asyncio.timeout(self.policy.request_timeout_seconds):
                count = await self._client.responses.input_tokens.count(**payload)
            n = count.input_tokens
            if type(n) is not int or n < 0 or n > self.policy.max_input_tokens:
                self._fail("MODEL_INPUT_LIMIT","INPUT_TOKEN_LIMIT_OR_INVALID_COUNT")
            self.token_count["counted_input_tokens"] += n
            self.last_call_metadata.update(counted_input_tokens=n,network_stage="GENERATION")
            async with asyncio.timeout(self.policy.request_timeout_seconds):
                response = await self._client.responses.create(**payload,
                    max_output_tokens=self.policy.max_output_tokens,store=False,background=False,stream=False,
                    service_tier="default",prompt_cache_options={"mode":"explicit"})
        if (self.clock()-state["started"]>self.policy.report_deadline_seconds
            or self.clock()-self._started>self.policy.run_deadline_seconds):
            self._fail("MODEL_TIMEOUT","REPORT_OR_RUN_DEADLINE")
        self.last_call_metadata.update(response_id=response.id,returned_model=response.model,
            request_id=getattr(response,"_request_id",None),response_status=response.status)
        usage = getattr(response,"usage",None)
        if usage is None or any(type(v) is not int or v<0 for v in (
            getattr(usage,"input_tokens",None),getattr(usage,"output_tokens",None))):
            self._halted=True
            self._fail("MODEL_USAGE_UNKNOWN","MISSING_OR_INVALID_USAGE")
        cost = generation_cost_micro_usd(usage.input_tokens,usage.output_tokens)
        self.last_call_metadata.update(input_tokens=usage.input_tokens,output_tokens=usage.output_tokens,
            estimated_generation_micro_usd=cost)
        if (usage.input_tokens>self.policy.max_input_tokens or usage.output_tokens>self.policy.max_output_tokens
            or cost>amount or response.model!=self.policy.model):
            self._halted=True
            self._fail("MODEL_USAGE_MISMATCH","USAGE_OR_MODEL_OUTSIDE_APPROVED_POLICY")
        self.ledger.settle(reservation,cost)
        self.last_call_metadata["usage_status"]="GENERATION_ESTIMATE_SETTLED"
        if response.status != "completed":
            self._fail("MODEL_INCOMPLETE" if response.status=="incomplete" else "MODEL_SERVICE_ERROR","RESPONSE_NOT_COMPLETED")
        output=[item.model_dump(mode="json",exclude_none=True) for item in response.output]
        if any(c.get("type")=="refusal" for item in output for c in item.get("content",[])):
            return '{"action":"refuse"}'
        calls=[item for item in output if item.get("type")=="function_call"]
        allowed={tool["name"] for tool in payload["tools"]}
        if (len(calls)!=1 or any(item.get("type") not in {"function_call","reasoning"} for item in output)
            or calls[0].get("name") not in allowed or calls[0].get("status")!="completed"):
            # Item types and function names only, so a rejected shape can be diagnosed without its text.
            self.last_call_metadata["output_items"]=[item.get("name") or item.get("type") for item in output]
            self._fail("INVALID_MODEL_RESPONSE","EXPECTED_ONE_ALLOWED_FUNCTION_CALL")
        call=calls[0]
        raw=call["arguments"]
        try:
            if len(raw.encode("utf-8"))>MAX_RESPONSE_BYTES:
                self._fail("RESPONSE_LIMIT","RESPONSE_BYTES_EXCEEDED")
            reply=state["schema"].validate_python(parse_json(raw))
        except (ValueError,UnicodeError,RecursionError):
            self._fail("INVALID_MODEL_RESPONSE","INVALID_FUNCTION_ARGUMENTS")
        if reply.action!=call["name"]:
            self._fail("INVALID_MODEL_RESPONSE","FUNCTION_ACTION_MISMATCH")
        # Only the proposal that is used must cite: B3's first proposal still goes to self-review,
        # just as C's verify output is not checked until the coordinator answers.
        final = (state["split"] or state.get("pending") == "propose"
                 or self.policy.max_model_calls_per_report <= MAX_MODEL_CALLS)
        if isinstance(reply, RuleProposalReply) and not reply.rule_refs and state["must_cite"] and final:
            self._fail("INVALID_MODEL_RESPONSE", "MISSING_RULE_CITATION")
        if not state["split"] and reply.action in {"lookup_evidence","propose"}:
            state["history"]=[*payload["input"],*output]
            state["call_id"]=call["call_id"]
            state["pending"]=reply.action
        return canonical(reply)

    def close(self):
        try:
            if self._client is not None:
                self._runner.run(self._client.close())
        finally:
            self._runner.close()
