//! Public process labels owned by one dispatch, never credentials or controller state.
use std::collections::BTreeMap;

use crate::native_v2_runner::{DriverInvocation, NodeRole, NodeRunnerError};

const NAMES: [&str; 7] = [
    "LASTSHOT_RUN_ID",
    "LASTSHOT_NODE_NAME",
    "LASTSHOT_NODE_KIND",
    "LASTSHOT_NODE_INSTANCE_ID",
    "LASTSHOT_EXECUTION_REF",
    "LASTSHOT_NODE_ATTEMPT",
    "LASTSHOT_NODE_ITERATION",
];

pub(crate) fn is_execution_environment_name(name: &str, windows: bool) -> bool {
    NAMES
        .iter()
        .chain([&"LASTSHOT_STEERING_CAPABILITY"])
        .any(|owned| {
            if windows {
                owned.eq_ignore_ascii_case(name)
            } else {
                *owned == name
            }
        })
}

/// Apply after native, base and declared environment merges. Never changes the host environment.
pub(crate) fn apply_execution_environment(
    environment: &mut BTreeMap<String, String>,
    invocation: &DriverInvocation,
) -> Result<(), NodeRunnerError> {
    apply_for_platform(environment, invocation, cfg!(windows))
}

fn apply_for_platform(
    environment: &mut BTreeMap<String, String>,
    invocation: &DriverInvocation,
    windows: bool,
) -> Result<(), NodeRunnerError> {
    environment.retain(|name, _| {
        if windows {
            !name.eq_ignore_ascii_case("LASTSHOT_INPUTS")
        } else {
            name != "LASTSHOT_INPUTS"
        }
    });
    if let Some(location) = invocation.file_roots.first().and_then(|root| root.parent()) {
        environment.insert(
            "LASTSHOT_INPUTS".into(),
            location.to_string_lossy().into_owned(),
        );
    }
    let kind = match invocation.role {
        NodeRole::Worker => "step",
        NodeRole::Verifier => "verifier",
        NodeRole::GitDelivery | NodeRole::CommentDelivery => {
            return Err(NodeRunnerError::InvalidRole);
        }
    };
    let reference = &invocation.node.reference;
    let execution = reference
        .public_execution()
        .map_err(|_| NodeRunnerError::Driver)?;
    let values = [
        reference
            .public_run_id
            .as_ref()
            .unwrap_or(&reference.run_id)
            .as_str()
            .to_owned(),
        reference.node.as_str().to_owned(),
        kind.to_owned(),
        reference.node_instance.to_string(),
        execution.as_str().to_owned(),
        invocation.dispatch.attempt.to_string(),
        invocation.dispatch.iteration.to_string(),
    ];
    environment.retain(|name, _| !is_execution_environment_name(name, windows));
    environment.extend(
        NAMES
            .into_iter()
            .zip(values)
            .map(|(name, value)| (name.to_owned(), value)),
    );
    Ok(())
}

#[cfg(test)]
mod tests;
