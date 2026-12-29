/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 Electronic Arts Inc.
**
**	This program is free software: you can redistribute it and/or modify
**	it under the terms of the GNU General Public License as published by
**	the Free Software Foundation, either version 3 of the License, or
**	(at your option) any later version.
**
**	This program is distributed in the hope that it will be useful,
**	but WITHOUT ANY WARRANTY; without even the implied warranty of
**	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
**	GNU General Public License for more details.
**
**	You should have received a copy of the GNU General Public License
**	along with this program.  If not, see <http://www.gnu.org/licenses/>.
*/
// Modified 2025-2026 by Olcay Seygan for Zero Hour Reforged; see the git history.
// Modified 2026 by İlyas Akın for the macOS/Linux port; see NOTICE.md and the git history.

////////////////////////////////////////////////////////////////////////////////
//																																						//
//  (c) 2001-2003 Electronic Arts Inc.																				//
//																																						//
////////////////////////////////////////////////////////////////////////////////

// FILE: Upgrade.h ////////////////////////////////////////////////////////////////////////////////
// Author: Colin Day, March 2002
// Desc:   Upgrade system for players
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#ifndef __UPGRADE_H_
#define __UPGRADE_H_

// USER INCLUDES //////////////////////////////////////////////////////////////////////////////////
#include "Common/AudioEventRTS.h"
#include "Common/INI.h"
#include "Common/Snapshot.h"

// FORWARD REFERENCES /////////////////////////////////////////////////////////////////////////////
class Player;
class Object;
class UpgradeTemplate;
class ThingTemplate;
enum NameKeyType : Int;
class Image;
enum AcademyClassificationType : Int;

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
enum UpgradeStatusType : Int
{
	UPGRADE_STATUS_INVALID = 0,
	UPGRADE_STATUS_IN_PRODUCTION,
	UPGRADE_STATUS_COMPLETE
};

//The maximum number of upgrades. 
// How many distinct upgrades the game may know about.  A mod that adds its own runs into this, and
// the failure is silent - the mask simply has no bit left for the new one.  The mask is a bit
// field, so raising it costs 48 bytes per player and per object that carries one.  512 ran out under
// -modfactions with five mods (Contra, ShockWave, Shockwave Chaos, The End of Days and Tiberian Dawn
// Redux) at The End of Days' upgrade 513, about 700 in all.  1024 ran out with all eight installed mods
// at once, the stock game's own upgrades and the fork's talents still to come after Tiberian Dawn Redux's.
#define UPGRADE_MAX_COUNT 2048

typedef BitFlags<UPGRADE_MAX_COUNT, 6>	UpgradeMaskType;

#define MAKE_UPGRADE_MASK(k) UpgradeMaskType(UpgradeMaskType::kInit, (k))
#define MAKE_UPGRADE_MASK2(k,a) UpgradeMaskType(UpgradeMaskType::kInit, (k), (a))
#define MAKE_UPGRADE_MASK3(k,a,b) UpgradeMaskType(UpgradeMaskType::kInit, (k), (a), (b))
#define MAKE_UPGRADE_MASK4(k,a,b,c) UpgradeMaskType(UpgradeMaskType::kInit, (k), (a), (b), (c))
#define MAKE_UPGRADE_MASK5(k,a,b,c,d) UpgradeMaskType(UpgradeMaskType::kInit, (k), (a), (b), (c), (d))

inline Bool TEST_UPGRADE_MASK( const UpgradeMaskType& m, Int index ) 
{ 
	return m.test( index ); 
}

inline Bool TEST_UPGRADE_MASK_ANY( const UpgradeMaskType& m, const UpgradeMaskType& mask ) 
{ 
	return m.anyIntersectionWith( mask );
}

inline Bool TEST_UPGRADE_MASK_MULTI( const UpgradeMaskType& m, const UpgradeMaskType& mustBeSet, const UpgradeMaskType& mustBeClear )
{
	return m.testSetAndClear( mustBeSet, mustBeClear );
}

inline Bool UPGRADE_MASK_ANY_SET( const UpgradeMaskType& m) 
{ 
	return m.any(); 
}

inline void CLEAR_UPGRADE_MASK( UpgradeMaskType& m ) 
{ 
	m.clear(); 
}

inline void SET_ALL_UPGRADE_MASK_BITS( UpgradeMaskType& m )
{
	m.clear( );
	m.flip( );
}

inline void FLIP_UPGRADE_MASK( UpgradeMaskType& m )
{
	m.flip();
}


//-------------------------------------------------------------------------------------------------
/** NW: what the upgrades an owner and an object have make of a unit, the sum of their UnitModifier lines.
	* Hundredths of a percent and whole numbers, so every machine adds them up alike in any order.  Nothing
	* here is saved: it is always worked out again from the upgrade masks. */
//-------------------------------------------------------------------------------------------------
enum UnitModifierField : Int
{
	UNITMOD_COST = 0,
	UNITMOD_BUILD_TIME,
	UNITMOD_SPEED,
	UNITMOD_HEALTH,
	UNITMOD_DAMAGE,
	UNITMOD_RATE_OF_FIRE,
	UNITMOD_RANGE,
	UNITMOD_CLIP,
	UNITMOD_FLARES,

	UNITMOD_COUNT
};

enum { UNITMOD_WHOLE = 10000 };		///< 100% in the unit the fields are kept in

struct UnitModifier
{
	Int m_change[ UNITMOD_COUNT ];

	UnitModifier() { clear(); }
	void clear() { for( Int i = 0; i < UNITMOD_COUNT; ++i ) m_change[ i ] = 0; }
	Bool any() const
	{
		for( Int i = 0; i < UNITMOD_COUNT; ++i )
			if( m_change[ i ] != 0 )
				return TRUE;
		return FALSE;
	}
	Bool isSameAs( const UnitModifier &that ) const
	{
		for( Int i = 0; i < UNITMOD_COUNT; ++i )
			if( m_change[ i ] != that.m_change[ i ] )
				return FALSE;
		return TRUE;
	}
	Int whole( UnitModifierField field ) const { return UNITMOD_WHOLE + m_change[ field ]; }		///< 10900 for +9%
	Real factor( UnitModifierField field ) const { return (Real)whole( field ) / (Real)UNITMOD_WHOLE; }
};

/// NW: a count, a cost or a time with a change on it, rounded up; 0 stays 0
inline Int UnitModifier_applyUp( Int value, Int change )
{
	if( value <= 0 || change == 0 )
		return value;
	return (Int)( ( (Int64)value * ( UNITMOD_WHOLE + change ) + ( UNITMOD_WHOLE - 1 ) ) / UNITMOD_WHOLE );
}

/// NW: a unit's price with a change on it, up to the next 5; a price nothing changes is left as it was
inline Int UnitModifier_applyToCost( Int cost, Int change )
{
	if( cost <= 0 || change == 0 )
		return cost;
	return ( UnitModifier_applyUp( cost, change ) + 4 ) / 5 * 5;
}

/// NW: one UnitModifier line of an Upgrade block
struct UnitModifierLine
{
	std::vector< AsciiString > m_targets;					///< as written, a trailing * is a prefix; empty: the object the upgrade is on
	std::vector< UnsignedShort > m_targetIDs;			///< the templates they name, sorted (UpgradeCenter::resolveLinks)
	UnitModifier m_modifier;
};

//-------------------------------------------------------------------------------------------------
/** A single upgrade *INSTANCE* */
//-------------------------------------------------------------------------------------------------
class Upgrade : public MemoryPoolObject,
								public Snapshot
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( Upgrade, "Upgrade" )

public:

	Upgrade( const UpgradeTemplate *upgradeTemplate );
	// virtual destructor prototypes provided by memory pool object

	/// get the upgrade template for this instance
	const UpgradeTemplate *getTemplate( void ) const { return m_template; }

	// status access
	UpgradeStatusType getStatus( void ) const { return m_status; }						///< get status
	void setStatus( UpgradeStatusType status ) { m_status = status; }		///< set the status

	// friend access methods
	void friend_setNext( Upgrade *next ) { m_next = next; }
	void friend_setPrev( Upgrade *prev ) { m_prev = prev; }
	Upgrade *friend_getNext( void ) { return m_next; }
	Upgrade *friend_getPrev( void ) { return m_prev; }

protected:

	// snapshot methods
	virtual void crc( Xfer *xfer );
	virtual void xfer( Xfer *xfer );
	virtual void loadPostProcess( void );

	const UpgradeTemplate *m_template;	///< template this upgrade instance is based on
	UpgradeStatusType m_status;							///< status of upgrade
	Upgrade *m_next;				///< next
	Upgrade *m_prev;				///< prev

};

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
enum UpgradeType
{
	UPGRADE_TYPE_PLAYER = 0,						// upgrade applies to a player as a whole
	UPGRADE_TYPE_OBJECT,								// upgrade applies to an object instance only

	NUM_UPGRADE_TYPES,		// keep this last
};
extern const char *TheUpgradeTypeNames[]; //Change above, change this!

//-------------------------------------------------------------------------------------------------
/** A single upgrade template definition */
//-------------------------------------------------------------------------------------------------
class UpgradeTemplate : public MemoryPoolObject
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( UpgradeTemplate, "UpgradeTemplate" )

public:

	UpgradeTemplate( void );
	// virtual destructor defined by memory pool object

	Int calcTimeToBuild( Player *player ) const;			///< time in logic frames it will take this player to "build" this UpgradeTemplate
	Int calcCostToBuild( Player *player ) const;			///< calc the cost to build this upgrade, in money: 0 for one paid in research points
	Int getResearchCost( void ) const { return m_researchCost; }		///< NW: its price in research points, 0 when it is bought with money

	// NW: unit modifiers, tiers and salvage
	static void parseUnitModifier( INI *ini, void *instance, void *store, const void *userData );
	Bool hasUnitModifiers( void ) const { return !m_unitModifiers.empty(); }
	Bool modifiesUnit( const ThingTemplate *thing ) const;				///< one of its UnitModifier lines names this template
	void addUnitModifiers( const ThingTemplate *thing, UnitModifier *total ) const;
	Int getModifierGroupID( void ) const { return m_modifierGroupID; }		///< -1 for none
	Int getModifierLevel( void ) const { return m_modifierLevel; }
	Int getSalvageLevel( void ) const { return m_salvageLevel; }
	const UpgradeTemplate *getRequiredUpgrade( void ) const { return m_requiredUpgrade; }
	Int getMaskBit( void ) const { return (Int)m_nameKey - 1; }		///< see setUpgradeNameKey

	// field access
	void setUpgradeName( const AsciiString& name ) { m_name = name; }
	const AsciiString& getUpgradeName( void ) const { return m_name; }
	/** Not a NameKeyGenerator key, whatever the name says: the upgrade's mask bit plus one, which every
		* machine derives alike from the checksummed INI order (and the map.ini both ends load).  It is
		* what MSG_QUEUE_UPGRADE and MSG_CANCEL_UPGRADE carry; a real NameKey is a first-use number
		* local to the process, and two installs that keyed names in another order read one player's
		* upgrade as another, or as none, so the sender paid for it and the others did not. */
	void setUpgradeNameKey( NameKeyType key ) { m_nameKey = key; }
	NameKeyType getUpgradeNameKey( void ) const { return m_nameKey; }
	const AsciiString& getDisplayNameLabel( void ) const { return m_displayNameLabel; }
	UpgradeMaskType getUpgradeMask() const { return m_upgradeMask; }
	UpgradeType getUpgradeType( void ) const { return m_type; }
	const AudioEventRTS* getResearchCompleteSound() const { return &m_researchSound; }
	const AudioEventRTS* getUnitSpecificSound() const { return &m_unitSpecificSound; }
	AcademyClassificationType getAcademyClassificationType() const { return m_academyClassificationType; }

	/// inventory pictures
	void cacheButtonImage();
	const Image* getButtonImage() const { return m_buttonImage; }

	/// INI parsing
	const FieldParse *getFieldParse() const { return m_upgradeFieldParseTable; }

	// friend access methods for the UpgradeCenter ONLY
	void friend_setNext( UpgradeTemplate *next ) { m_next = next; }
	void friend_setPrev( UpgradeTemplate *prev ) { m_prev = prev; }
	UpgradeTemplate *friend_getNext( void ) { return m_next; }
	UpgradeTemplate *friend_getPrev( void ) { return m_prev; }
	const UpgradeTemplate *friend_getNext( void ) const { return m_next; }
	const UpgradeTemplate *friend_getPrev( void ) const { return m_prev; }
	void friend_setUpgradeMask( UpgradeMaskType mask ) { m_upgradeMask = mask; }
	void friend_makeVeterancyUpgrade(VeterancyLevel v);
	void friend_beginBlock( void ) { m_unitModifiersFromEarlierBlock = TRUE; }
	void friend_resolveLinks( void );
	void friend_setModifierGroupID( Int id ) { m_modifierGroupID = id; }
	const AsciiString& friend_getModifierGroup( void ) const { return m_modifierGroup; }

protected:

	UpgradeType m_type;									///< upgrade type (PLAYER or OBJECT)
	AsciiString m_name;									///< upgrade name
	NameKeyType m_nameKey;							///< name key
	AsciiString m_displayNameLabel;			///< String manager label for UI display name
	Real m_buildTime;										///< database # for how long it takes to "build" this
	Int m_cost;													///< cost for production 
	Int m_researchCost;									///< NW: ResearchCost, paid in research points in place of m_cost
	UpgradeMaskType m_upgradeMask;			///< Unique bitmask for this upgrade template
	AudioEventRTS	m_researchSound;			///< Sound played when upgrade researched.
	AudioEventRTS	m_unitSpecificSound;	///< Secondary sound played when upgrade researched.
	AcademyClassificationType m_academyClassificationType; ///< A value used by the academy to evaluate advice based on what players do.

	UpgradeTemplate *m_next;						///< next
	UpgradeTemplate *m_prev;						///< prev

	AsciiString m_buttonImageName;			///< "Queue" images to show in the build queue
	const Image *m_buttonImage;

	// NW
	std::vector< UnitModifierLine > m_unitModifiers;
	Bool m_unitModifiersFromEarlierBlock;		///< the lines above are not this block's: its first one replaces them
	AsciiString m_modifierGroup;						///< of a group's owned upgrades only the highest level counts
	Int m_modifierGroupID;									///< the group's number in this match, -1 for none
	Int m_modifierLevel;
	AsciiString m_requiredUpgradeName;			///< RequiresUpgrade, the tier before
	const UpgradeTemplate *m_requiredUpgrade;
	Int m_salvageLevel;											///< how far salvage may take this player's vehicles, 0: not a salvage upgrade

	/// INI field table
	static const FieldParse m_upgradeFieldParseTable[];		///< the parse table

};

//-------------------------------------------------------------------------------------------------
/** The upgrade center keeps some basic information about the possible upgrades */
//-------------------------------------------------------------------------------------------------
class UpgradeCenter : public SubsystemInterface
{

public:

	UpgradeCenter( void );
	virtual ~UpgradeCenter( void );

	void init( void );												///< subsystem interface
	void reset( void );												///< subsystem interface
	void update( void ) { }										///< subsystem interface

	UpgradeTemplate *firstUpgradeTemplate( void );	///< return the first upgrade template
	const UpgradeTemplate *findUpgradeByKey( NameKeyType key ) const;		///< find upgrade by getUpgradeNameKey(), the mask bit plus one
	const UpgradeTemplate *findUpgrade( const AsciiString& name ) const;				///< find and return upgrade by name
	const UpgradeTemplate *findVeterancyUpgrade(VeterancyLevel level) const;				///< find and return upgrade by name

	UpgradeTemplate *newUpgrade( const AsciiString& name );				///< allocate, link, and return new upgrade

	/// does this player have all the necessary things to make this upgrade
	Bool usesResearchPoints( void ) const;		///< NW: some upgrade is priced in research points
	Bool canAffordUpgrade( Player *player, const UpgradeTemplate *upgradeTemplate, Bool displayReason = FALSE ) const;
	std::vector<AsciiString> getUpgradeNames( void ) const;	// For WorldBuilder only!!!

	// NW: read by the computer players' workers side by side, so nothing here caches on a read
	void resolveLinks( void );							///< names to templates, once a match and after its map.ini
	Bool hasUnitModifiers( void ) const { return !m_modifierUpgrades.empty(); }
	/// what the upgrades in the masks make of a unit of this template; `objectMask` may be NULL.  FALSE: nothing
	Bool findUnitModifier( const ThingTemplate *thing, const UpgradeMaskType &playerMask, const UpgradeMaskType *objectMask,
												 UnitModifier *total ) const;
	/// RequiresUpgrade is met; `object` is who a required object upgrade has to be on, NULL to leave that unasked
	Bool isUnlocked( const Player *player, const Object *object, const UpgradeTemplate *upgradeTemplate ) const;
	/// the furthest salvage may take this player's vehicles: 3 (no limit) while no upgrade has a SalvageLevel
	Int getSalvageLimit( const Player *player ) const;

	static void parseUpgradeDefinition( INI *ini );


protected:

	void linkUpgrade( UpgradeTemplate *upgrade );			///< link upgrade to list
	void unlinkUpgrade( UpgradeTemplate *upgrade );		///< remove upgrade from list

	UpgradeTemplate *m_upgradeList;										///< list of all upgrades we can have
	Int m_nextTemplateMaskBit;												///< Each instantiated UpgradeTemplate will be given a Int64 bit as an identifier
	Bool buttonImagesCached;

	/// Each upgrade a map.ini changed, with a copy of what it was, in the order it changed them; reset() puts them back.
	std::vector< std::pair<UpgradeTemplate *, UpgradeTemplate *> > m_beforeMapOverrides;
	/// The upgrades a map.ini added, and the mask bit the first of them took; reset() removes them and hands the bits back.
	std::vector< UpgradeTemplate * > m_addedByMap;
	Int m_maskBitBeforeMapOverrides;

	std::vector< const UpgradeTemplate * > m_modifierUpgrades;		///< NW: those with a UnitModifier line, for this match
	std::vector< const UpgradeTemplate * > m_salvageUpgrades;			///< NW: those with a SalvageLevel, for this match

};

// EXTERNALS //////////////////////////////////////////////////////////////////////////////////////
extern UpgradeCenter *TheUpgradeCenter;

#endif  // end __UPGRADE_H_
