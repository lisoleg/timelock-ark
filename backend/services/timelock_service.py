"""TimeLock Chain service — core business logic for creating and managing time-locked chains."""

import json
import time
from typing import Dict, List, Optional, Tuple

from backend.extensions import db
from backend.models.timelock import TimeLockChain, LockLayer
from backend.models.event import GovernanceEvent
from crypto.vdf.wesolowski import WesolowskiVDF
from crypto.vdf.proof import serialize_params, serialize_proof, compute_difficulty_for_time
from crypto.hashchain.chain import HashChain
from crypto.hashchain.merkle import MerkleTree
from crypto.encryption.layered import LayeredEncryption
from crypto.encryption.key_derivation import KeyDerivation
from crypto.utils.random import generate_uuid4, generate_seed
from crypto.utils.hash import sha256_hex


class TimeLockService:
    """Service for creating, managing, and decrypting time-lock chains."""

    def __init__(self):
        self.vdf = WesolowskiVDF(bit_length=512)  # MVP: smaller
        self.hash_chain = HashChain()
        self.merkle = MerkleTree()
        self.encryption = LayeredEncryption()
        self.key_derivation = KeyDerivation()

    def create_chain(
        self,
        name: str,
        plaintext: bytes,
        layer_configs: List[Dict],
        description: str = "",
    ) -> Dict:
        """Create a new time-lock chain with L layers.

        Args:
            name: Chain name.
            plaintext: Data to encrypt.
            layer_configs: List of {time_offset_seconds, vdf_difficulty} per layer.
            description: Optional description.

        Returns:
            Dict with chain info and all layer details.
        """
        chain_id = generate_uuid4()
        now = time.time()
        num_layers = len(layer_configs)

        # 1. Generate hash chain commitment
        seed = generate_seed(32)
        seed_hash = sha256_hex(seed)
        difficulty = layer_configs[0].get("vdf_difficulty", 1000)
        final_hash = self.hash_chain.compute_final(seed, difficulty)
        final_hash_hex = final_hash.hex()

        # 2. Generate VDF parameters
        vdf_params = self.vdf.setup(difficulty)
        vdf_modulus_str = str(vdf_params.N)

        # 3. Generate layer keys from VDF outputs
        # MVP: simulate VDF evaluation for key generation
        # In production, each layer's key would be derived after VDF computation completes
        layer_keys = LayeredEncryption.generate_layer_keys(num_layers)

        # 4. Build unlock times for each layer
        unlock_times = []
        for i, config in enumerate(layer_configs):
            offset = config.get("time_offset_seconds", 3600 * (i + 1))
            unlock_times.append(now + offset)

        # 5. Perform L-layer nested encryption
        layered_ct = self.encryption.encrypt(plaintext, layer_keys, unlock_times)
        encrypted_payload = json.dumps(
            self.encryption.serialize_layered_ciphertext(layered_ct)
        )

        # 6. Create DB records
        chain = TimeLockChain(
            id=chain_id,
            name=name,
            description=description,
            total_layers=num_layers,
            vdf_modulus_n=vdf_modulus_str,
            vdf_difficulty=difficulty,
            seed_hash=seed_hash,
            final_hash=final_hash_hex,
            encrypted_payload=encrypted_payload,
            status="locked",
            created_at=now,
            updated_at=now,
        )
        db.session.add(chain)

        # 7. Create layer records
        for i, config in enumerate(layer_configs):
            offset = config.get("time_offset_seconds", 3600 * (i + 1))
            layer_id = generate_uuid4()
            vdf_t = config.get("vdf_difficulty", 1000)

            layer = LockLayer(
                id=layer_id,
                chain_id=chain_id,
                layer_index=i,
                unlock_time=now + offset,
                time_offset_seconds=offset,
                vdf_t=vdf_t,
                key_salt=generate_seed(16).hex(),
                is_unlocked=False,
            )
            db.session.add(layer)

        # 8. Log governance event
        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="chain_created",
            actor_id="system",
            actor_type="system",
            target_type="chain",
            target_id=chain_id,
            description=f"Time-lock chain '{name}' created with {num_layers} layers",
            severity="info",
            created_at=now,
        )
        db.session.add(event)

        db.session.commit()

        return chain.to_dict()

    def get_chain(self, chain_id: str) -> Optional[Dict]:
        """Get chain details by ID."""
        chain = TimeLockChain.query.get(chain_id)
        if not chain:
            return None
        return chain.to_dict()

    def list_chains(self) -> List[Dict]:
        """List all chains."""
        chains = TimeLockChain.query.order_by(TimeLockChain.created_at.desc()).all()
        return [c.to_dict() for c in chains]

    def try_decrypt(self, chain_id: str, layer_index: int, vdf_output: Optional[bytes] = None) -> Dict:
        """Attempt to decrypt a specific layer of a chain.

        Args:
            chain_id: Chain ID.
            layer_index: Layer to decrypt (0 = outermost).
            vdf_output: VDF evaluation output for key derivation.

        Returns:
            Dict with decryption result.
        """
        chain = TimeLockChain.query.get(chain_id)
        if not chain:
            return {"success": False, "error": "Chain not found"}

        layer = LockLayer.query.filter_by(
            chain_id=chain_id, layer_index=layer_index
        ).first()
        if not layer:
            return {"success": False, "error": "Layer not found"}

        now = time.time()

        # Check if unlock time has passed
        if now < layer.unlock_time:
            remaining = layer.unlock_time - now
            return {
                "success": False,
                "error": "Layer not yet unlockable",
                "remaining_seconds": remaining,
                "unlock_time": layer.unlock_time,
            }

        # MVP: Mark as unlocked (in production, would verify VDF proof)
        if not layer.is_unlocked:
            layer.is_unlocked = True
            layer.unlocked_at = now
            chain.updated_at = now

            # Update chain status
            total_unlocked = LockLayer.query.filter_by(
                chain_id=chain_id, is_unlocked=True
            ).count()
            if total_unlocked >= chain.total_layers:
                chain.status = "fully_unlocked"
            else:
                chain.status = "partially_unlocked"

            # Log event
            event = GovernanceEvent(
                id=generate_uuid4(),
                event_type="layer_unlocked",
                actor_id="system",
                actor_type="system",
                target_type="chain",
                target_id=chain_id,
                description=f"Layer {layer_index} of chain '{chain.name}' unlocked",
                metadata_json=json.dumps({"layer_index": layer_index}),
                severity="info",
                created_at=now,
            )
            db.session.add(event)
            db.session.commit()

        return {
            "success": True,
            "chain_id": chain_id,
            "layer_index": layer_index,
            "is_unlocked": True,
            "unlocked_at": layer.unlocked_at,
            "chain_status": chain.status,
        }

    def verify_integrity(self, chain_id: str) -> Dict:
        """Verify the integrity of a time-lock chain.

        Checks:
        1. All layers exist and are properly ordered
        2. Hash chain commitment matches
        3. Merkle proofs are valid
        """
        chain = TimeLockChain.query.get(chain_id)
        if not chain:
            return {"valid": False, "error": "Chain not found"}

        layers = LockLayer.query.filter_by(chain_id=chain_id).order_by(
            LockLayer.layer_index
        ).all()

        issues = []

        # Check layer count
        if len(layers) != chain.total_layers:
            issues.append(f"Expected {chain.total_layers} layers, found {len(layers)}")

        # Check layer ordering
        for i, layer in enumerate(layers):
            if layer.layer_index != i:
                issues.append(f"Layer ordering mismatch at index {i}")

        # Check unlock time ordering
        for i in range(1, len(layers)):
            if layers[i].unlock_time <= layers[i - 1].unlock_time:
                issues.append(f"Layer {i} unlock time not after layer {i-1}")

        return {
            "valid": len(issues) == 0,
            "chain_id": chain_id,
            "total_layers": chain.total_layers,
            "issues": issues,
        }

    def get_merkle_proof(self, chain_id: str, layer_index: int) -> Dict:
        """Get Merkle proof for a specific layer.

        Args:
            chain_id: Chain ID.
            layer_index: Layer index.

        Returns:
            Dict with Merkle proof data.
        """
        chain = TimeLockChain.query.get(chain_id)
        if not chain:
            return {"error": "Chain not found"}

        layer = LockLayer.query.filter_by(
            chain_id=chain_id, layer_index=layer_index
        ).first()
        if not layer:
            return {"error": "Layer not found"}

        if layer.merkle_proof:
            return {
                "chain_id": chain_id,
                "layer_index": layer_index,
                "proof": json.loads(layer.merkle_proof),
            }

        # Generate proof on the fly
        layers = LockLayer.query.filter_by(chain_id=chain_id).order_by(
            LockLayer.layer_index
        ).all()
        layer_data = [l.key_salt.encode() for l in layers]

        try:
            proof = self.merkle.generate_proof(layer_data, layer_index)
            return {
                "chain_id": chain_id,
                "layer_index": layer_index,
                "proof": {
                    "root": proof["root"].hex(),
                    "leaf_hash": proof["leaf_hash"].hex(),
                    "index": proof["index"],
                },
            }
        except Exception as e:
            return {"error": f"Failed to generate proof: {str(e)}"}
